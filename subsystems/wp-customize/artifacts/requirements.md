# Overview

Build a clean REST API service using Python 3.11, FastAPI, and PostgreSQL. Implement the core WordPress domain entities—posts, pages, users, comments, categories, tags, media, widgets, and options—with `/wp-json/wp/v2/*`-compatible routes and a `/health` endpoint. The route namespace and named entities define the target scope; they do not establish unspecified resource wire contracts.

Replace legacy WordPress cookie/nonce authentication with JWT Bearer authentication using PyJWT/passlib and role-based access control. Preserve the documented Customizer, navigation-menu, widget, and selective-refresh behaviors in the migration where applicable. The documented `customize-menus` nonce remains required for the specified navigation-menu operations; it does not define the target service’s general authentication mechanism.

The analysis identifies five PHP route handlers among 43 parsed PHP files. Their individual paths, methods, request fields, response fields, and status codes are not supplied. Review the handlers in the source before deciding whether additional compatibility is required; do not infer contracts from their count.

**Out of scope:** inventing undocumented resource wire contracts or legacy handler behavior, and claiming full WordPress runtime or theme compatibility beyond the documented behaviors and target scope.

# Functional Requirements

1. **Customizer manager**

   The service shall:

   - Merge defaults for `changeset_uuid`, `theme`, `messenger_channel`, `settings_previewed`, `autosaved`, and `branching`.
   - Generate a UUIDv4 changeset identifier when `changeset_uuid` is absent.
   - Resolve the theme from `customize_theme`, then deprecated `theme`, using unslashed request values.
   - Accept a selected theme only when file validation succeeds; otherwise use the active or default theme.
   - Sanitize the messenger channel as a key.
   - Convert supplied `settings_previewed`, `autosaved`, and `branching` values to booleans.
   - Default previewing and autosave to disabled, branching and settings preview to enabled, and the initial core component list to `nav_menus`.
   - Omit widgets for block themes and include them otherwise.
   - Filter core components, always initialize selective refresh, and initialize widgets and navigation menus only when enabled.
   - Register the `setup_theme` and `wp_loaded` lifecycle callbacks.
   - Disable cron during Customizer processing.
   - Disable core and update-check initialization while rendering controls.

2. **Navigation-menu initialization and authorization**

   The service shall:

   - Store the manager and capture current navigation-menu locations before theme-switch processing.
   - Always register registration, dynamic-setting, and created-post behavior.
   - Register AJAX, nonce, script, preview, and selective-refresh behavior only when the current user has `edit_theme_options`.
   - Add the `customize-menus` nonce under the `customize-menus` key.
   - Require the `customize-menus` nonce and `edit_theme_options` capability for available-items and search requests.
   - Return `-1` for unauthorized available-items requests.

3. **Available navigation-menu items**

   The service shall:

   - Accept either an `item_types` array or legacy `type` and `object` fields.
   - Return `nav_menus_missing_type_or_object_parameter` when type/object data is missing.
   - Require non-empty type and object values, sanitize both as keys, default page to `0`, and apply absolute-integer semantics.
   - Return item-query failures as JSON errors.
   - Return successful results under `items`, keyed by the original `type:object` pair.
   - Reject unregistered post types with `nav_menus_invalid_post_type`.
   - On the first page, prioritize and exclude the configured front page, posts page, and published privacy-policy page.
   - Add a synthetic `Home` custom-link item using the home URL when no static front page is configured.
   - Add archive-link items before eligible non-`post` post types with archives.
   - Prepend matching posts listed in `nav_menus_created_posts`.
   - Limit post results to 10 items per page, offset by `10 * page`, sort by date descending, and exclude prioritized page IDs.
   - Label untitled posts as `#ID (no title)`.
   - HTML-entity-decode post titles and taxonomy names.
   - Limit taxonomy results to 10 items per page, offset by `10 * page`, order by term count descending, and propagate query errors.
   - Apply the documented available-items transformation before returning results.

4. **Navigation-menu search**

   The service shall:

   - Require search text and return `nav_menus_missing_search_parameter` when it is absent.
   - Convert page numbers to absolute integers and force them to at least `1`.
   - Unslash and sanitize search text as a text field.
   - Return a `No results found.` JSON error when no results exist.
   - Return non-empty results under `items`.

5. **Widget settings and selective refresh**

   The service shall:

   - Recognize the documented core widget ID bases, including archives, calendar, categories, media widgets, navigation menus, posts, RSS, search, taxonomy, and text widgets.
   - Recognize dynamic setting IDs matching `widget_<id_base>[<number>]` or `sidebars_widgets[<sidebar_id>]`.
   - Always register dynamic-setting, widget-initialization, and Customizer-registration behavior.
   - Register preview, AJAX-supporting, control, nonce, rendering, and selective-refresh behavior only for users with `edit_theme_options`.
   - Return an empty selective-refresh mapping unless the theme supports `customize-selective-refresh-widgets`.
   - Mark a widget refreshable only when its configured selective-refresh support value is non-empty, and cache the mapping.
   - Cache setting-type detection, return the first matching type, and return `null` for unmatched IDs.
   - Discover widget setting IDs from unsanitized Customizer post values and from an `update-widget` request containing `widget-id`.
   - Deduplicate discovered IDs before adding dynamic settings.
   - Preview settings only when the manager reports that settings should be previewed.
   - Return the supplied default for missing POST values and unslash present values.

6. **Widget theme switching and registration**

   The service shall:

   - Skip sidebar overriding during AJAX requests or when the previewed theme is already active.
   - During a non-AJAX inactive-theme preview, save the old sidebar assignment, inject it into `old_sidebars_widgets_data`, replace assignments using the documented widget-retrieval behavior, and clear the global sidebar cache.
   - Return current global sidebar assignments from the theme-switch sidebar option filter and set `array_version` to `3`.
   - Fire `load-widgets.php`, `widgets.php`, and `sidebar_admin_setup` during widget-control initialization.
   - Register widgets immediately in administration.
   - Defer front-end widget registration until the `wp` action.
   - Determine whether the widgets block editor is enabled and filter sidebar assignments through the preview callback before registration.

7. **Selective refresh**

   The service shall:

   - Identify a partial-render request from a non-empty `wp_customize_render_partials` POST value without treating that check alone as authorization or validation.
   - Require Customize preview and return `expected_customize_preview` with HTTP 403 otherwise. Preview state is the documented basis for the corresponding capability and nonce checks.
   - Require `partials` and return `missing_partials` with HTTP 400 when absent.
   - Set the response status to 200 before rendering, including on a 404 template.
   - Unslash and decode `partials` as an array, returning `malformed_partials` otherwise.
   - Identify dynamic partials by ID, skip already-registered partials, and register new partials only when the configured argument filter supplies constructor arguments.
   - Permit the configured dynamic-partial class filter.
   - Fire the before-render action with the refresh instance and partial context data.
   - Require container contexts to be arrays and return `malformed_container_contexts` otherwise.
   - Return `null` for unregistered partials or partials failing their capability check.
   - Render authorized partials once with `null` context when no contexts are supplied, or once for each supplied context.
   - Record handled render errors with the current partial ID, error number, message, file, and line, and report each handled error as handled.
   - Clear the current partial ID, restore the previous error handler, and fire the after-render action after rendering.
   - Include render errors only when debug display is enabled.
   - Export only partials passing capability checks.
   - Validate the manager’s unsanitized posted setting values when preparing the visible response, and prepare each setting validity for JavaScript.

8. **Core API and health endpoint**

   The service shall provide PostgreSQL-backed routes for posts, pages, users, comments, categories, tags, media, widgets, and options under `/wp-json/wp/v2/*`-compatible paths, plus `/health`.

   The supplied materials establish the resource scope and route namespace but do not establish undocumented resource fields, filters, response representations, or HTTP methods. Those details shall not be inferred from the route count and must be finalized as an explicit target API contract before implementation of each resource.

9. **Legacy route review**

   The five detected PHP route handlers shall be reviewed against the legacy source. The migration shall not assign them paths, methods, request fields, response fields, or status codes based only on the route count. Any additional compatibility shall be implemented only after each handler’s individual source contract is established.

10. **Authentication and authorization**

    The service shall:

    - Use JWT Bearer authentication with PyJWT/passlib.
    - Use role-based access control.
    - Replace legacy WordPress cookie/nonce authentication for general service authentication.
    - Enforce `edit_theme_options` for the documented protected Customizer-related operations.
    - Preserve the documented `customize-menus` nonce checks for navigation-menu operations.

    JWT claims, issuer and audience policy, signing algorithm, key rotation, token lifetime, password-hashing parameters, and the complete role-to-capability mapping are outside the supplied source and shall not be invented in this PRD. They must be defined in the target security configuration before production deployment.

# Non-Functional Requirements

- Use Python 3.11.
- Use FastAPI.
- Use PostgreSQL exclusively.
- Use SQLAlchemy with a PostgreSQL driver such as psycopg or asyncpg.
- Use parameterized queries only.
- Preserve established public API signatures where a contract exists.
- Validate and sanitize input at trust boundaries.
- Enforce authorization for protected operations.
- Do not expose sensitive values in responses or logs.
- Account for the scan report of one card-shaped value and no credential-shaped strings.
- Do not assume an existing legacy database schema, database driver, build tool, dependency, database call, or schema file.
- Do not claim full WordPress runtime, PHP-template, theme, or undocumented endpoint compatibility.

# Data Model

The target persistence model shall support the named resources:

- Posts
- Pages
- Users
- Comments
- Categories
- Tags
- Media
- Widgets
- Options

The supplied materials do not define columns, identifiers, relationships, import mappings, indexes, or database constraints. Those details must be defined in the target API and persistence contract before schema implementation. PostgreSQL is the sole persistence target.

```mermaid
erDiagram
    POSTS
    PAGES
    USERS
    COMMENTS
    CATEGORIES
    TAGS
    MEDIA
    WIDGETS
    OPTIONS
```

The diagram lists entity scope only and does not imply relationships or wire-level fields.

# Migration Constraints

- Replace **PHP (43)** with Python 3.11, FastAPI, and PostgreSQL.
- Replace **See source** authentication with JWT Bearer authentication using PyJWT/passlib and role-based access control.
- Use PostgreSQL exclusively through SQLAlchemy and a PostgreSQL driver.
- Use parameterized queries only.
- Port the five detected PHP file-routed handlers only after their individual source contracts are reviewed.
- Provide the specified core entity resources under `/wp-json/wp/v2/*`-compatible routes and provide `/health`.
- Preserve the documented Customizer manager, navigation-menu, widget, and selective-refresh behaviors.
- Preserve the documented `customize-menus` nonce checks for the applicable navigation-menu operations.
- Do not infer undocumented route contracts from the count of five handlers.
- Do not assume an existing legacy schema, database driver, database call, build tool, or dependency.
- Protect sensitive values, including the card-shaped value reported by the source scan, from generated responses and logs.
- Keep public API signatures stable where their contracts are established.
- Final resource fields, relationships, migrations, and detailed authentication policy must be captured in the target design before implementation; they are not present in the supplied repository analysis.

# Open Questions

None are blocking this PRD. The target stack, PostgreSQL-only persistence direction, authentication direction, named service scope, route namespace, and documented legacy behavior are established.

Undocumented resource methods, fields, filters, response representations, handler contracts, detailed persistence schema, and production JWT policy are explicitly deferred to their respective target contracts and shall not be inferred or fabricated.

```prd-envelope
{"acceptance_criteria":[{"criterion":"Customizer initialization preserves the documented defaults, input precedence, validation, component selection, lifecycle callbacks, and disabled actions.","evidence":["business rules: Customizer manager defaults and initialization","business rules: Customizer manager lifecycle callbacks and disabled actions"]},{"criterion":"Navigation-menu initialization and requests enforce the documented hook registration, nonce, and edit_theme_options behavior.","evidence":["business rules: Navigation menus initialization, authorization, and nonce behavior"]},{"criterion":"Available-item requests implement the documented validation, errors, prioritization, pagination, result construction, and transformation behavior.","evidence":["business rules: Available navigation-menu items"]},{"criterion":"Menu search implements the documented input validation, page normalization, sanitization, authorization, and empty or non-empty result behavior.","evidence":["business rules: Navigation-menu search"]},{"criterion":"Widget setting recognition, registration, selective-refresh mapping, discovery, deduplication, and POST-value handling match the documented behavior.","evidence":["business rules: Widgets setting recognition and registration"]},{"criterion":"Widget theme switching, option filtering, control initialization, and registration timing match the documented behavior.","evidence":["business rules: Widget theme switching and registration"]},{"criterion":"Selective-refresh requests implement the documented validation, preview-implied authorization behavior, rendering, handled-error reporting, cleanup, export, and setting-validation behavior.","evidence":["business rules: Selective refresh"]},{"criterion":"The target service uses Python 3.11, FastAPI, PostgreSQL, the specified core WordPress domain scope, /wp-json/wp/v2/*-compatible routes, and /health.","evidence":["matrix: target stack and five route handlers","context: target and ingest scan"]},{"criterion":"Authentication uses JWT Bearer authentication with PyJWT/passlib and role-based access control instead of legacy cookie/nonce authentication.","evidence":["matrix: authentication replacement","context: auth target"]},{"criterion":"The five detected route handlers are reviewed without assigning undocumented paths, methods, fields, or response contracts from their count alone.","evidence":["matrix: five PHP file-routed handlers","context: five route handlers","HITL decision: citation requirements"]}],"open_questions":[]}
```

## Tracked open questions

Answer at this gate with one line per question: `Q<n>: <answer>`. Only an explicit answer closes a question.

| ID | Question | Blocking | Status | Answer |
|---|---|---|---|---|
| Q1 | Which exact legacy paths, HTTP methods, request fields, response fields, and status codes belong to each of the five detected route handlers? | no | open |  |
| Q2 | Which JWT claims, token lifetime, signing-key rotation policy, password hashing parameters, and role-to-capability mapping should production use? | no | open |  |
| Q3 | Which additional legacy fields must be retained for import or backward compatibility beyond the fields required by the compatible API? | no | open |  |
| Q4 | What are the exact legacy paths, methods, request fields, response fields, and status codes for the five detected route handlers? | no | open |  |
| Q5 | What production JWT claims, token lifetime, signing-key rotation policy, password-hashing parameters, and role-to-capability mapping are required? | no | open |  |
| Q6 | Which additional legacy fields, if any, must be retained for import or backward compatibility? | no | open |  |
| Q7 | What are the individual legacy paths and contracts for the five detected route handlers, and which of them must be preserved beyond the specified core API? | no | open |  |
| Q8 | Which fields and relationships for the named entities must be retained for migration or compatibility beyond what the /wp-json/wp/v2 compatibility requirement establishes? | no | open |  |
| Q9 | What production JWT claims, issuer/audience policy, token lifetime, signing-key rotation policy, password-hashing parameters, and role-to-capability mapping are required? | no | open |  |
| Q10 | What exact resource methods, fields, filters, and response representations are required for each core resource? | no | open |  |


## 🐟 EGM Goldfish Review

EGM Goldfish Review: CHANGES REQUESTED
Blocking findings: 20, Advisory findings: 15

Blocking Issues:
- [egm-design] [BLOCKING] The specification declares “no blocking” open questions while explicitly deferring the core API contract: res
- [egm-design] [BLOCKING] The five PHP handlers are required to be reviewed, but their source paths and behavior are not included in th
- [egm-design] [BLOCKING] The authentication design is incomplete for production: JWT issuer/audience, algorithm, key storage and rotat
- [egm-design] [BLOCKING] The required `customize-menus` nonce is incompatible with the otherwise stateless JWT direction unless its is
- [egm-design] [BLOCKING] The PostgreSQL persistence design has no schema, constraints, relationship model, migration strategy, transac
- [egm-design] [BLOCKING] Several requirements depend on WordPress runtime concepts—hooks, themes, global sidebar state, template rende
- [egm-design] [BLOCKING] Resource routes are described only as “compatible” paths while methods, representations, filtering, paginatio
- [egm-design] [BLOCKING] Failure and consistency behavior is unspecified for key operations: concurrent Customizer changesets, widget/
- [egm-implementation-readiness] [BLOCKING] Core API contracts are explicitly undefined: posts, pages, users, comments, categories, tags, media, widgets,
- [egm-implementation-readiness] [BLOCKING] The persistence contract is missing. No column definitions, foreign keys, uniqueness rules, nullability, inde

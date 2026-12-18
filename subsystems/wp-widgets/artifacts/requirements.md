# Overview

Replace **PHP (23)** with a clean Python 3.11, FastAPI, and PostgreSQL REST API service. The service will implement the core WordPress domain entities—posts, pages, users, comments, categories, tags, media, widgets, and options—and expose `/wp-json/wp/v2/*`-compatible routes plus `/health`.

Replace the legacy WordPress cookie/nonce authentication with JWT Bearer authentication using PyJWT and passlib, with role-based access control. PostgreSQL is the exclusive persistence store, accessed through SQLAlchemy and a PostgreSQL driver such as psycopg or asyncpg. MySQL and `wpdb` are not in scope.

The text-widget behaviors documented in the business-rule dossier are in compatibility scope. Preserve their observable behavior using ordinary Python application logic, without requiring PHP hooks, filters, globals, or `DOMDocument`.

# Functional Requirements

1. **Widget registration:** Run parent registration first, register the text widget’s hooks only once, and register preview scripts only in preview mode.  
   **Evidence:** `wp-includes/widgets/class-wp-widget-text.php:52-74`

2. **Legacy instance classification:** Treat an instance as legacy if `visual` is set and false. Otherwise, treat it as non-legacy when `filter` is `content` or the text is empty. For remaining instances, treat it as legacy if auto-paragraphs are disabled and trimmed text contains a newline, the text contains an HTML comment, or `DOMDocument` is unavailable.  
   **Evidence:** `wp-includes/widgets/class-wp-widget-text.php:90-125`

3. **HTML classification:** Classify content as legacy if it contains an element outside `strong`, `em`, `b`, `i`, `u`, `s`, `ul`, `ol`, `li`, `hr`, `abbr`, `acronym`, `code`, `dfn`, `a`, and `img`; a non-exempt element with empty trimmed text; or an unrecognized attribute. Permit `href` on `a`, and `src` and `alt` on `img`. Exempt `img`, `hr`, and `iframe` from the empty-content check.  
   **Evidence:** `wp-includes/widgets/class-wp-widget-text.php:127-195`

4. **Gallery attributes:** On non-singular views, assign `id = -1` only when both `id` and `include` are empty; otherwise, return the existing attributes unchanged.  
   **Evidence:** `wp-includes/widgets/class-wp-widget-text.php:209-214`

5. **Visual mode:** Enable visual mode when `visual` and `filter` are both nonempty, or when the legacy `filter = content` marker is present. Upgrade enabled instances in memory to `filter = true` and `visual = true`.  
   **Evidence:** `wp-includes/widgets/class-wp-widget-text.php:235-245`

6. **Shortcode filter behavior:** During visual-mode processing, temporarily remove an existing `do_shortcode` filter on `widget_text` and restore it afterward at its original priority.  
   **Evidence:** `wp-includes/widgets/class-wp-widget-text.php:253-257`, `wp-includes/widgets/class-wp-widget-text.php:325-328`

7. **Rendering context and gallery guard:** Use the queried object as post context for singular views and `null` otherwise, then restore the previous context. Install the gallery-attribute guard for content processing and remove it afterward.  
   **Evidence:** `wp-includes/widgets/class-wp-widget-text.php:259-270`, `wp-includes/widgets/class-wp-widget-text.php:321-323`

8. **Title and text defaults:** Default the title and text to empty strings. Pass the title through `widget_title` and the text through `widget_text`.  
   **Evidence:** `wp-includes/widgets/class-wp-widget-text.php:230-236`, `wp-includes/widgets/class-wp-widget-text.php:283`

9. **Text processing:** Pass visual-mode text through `widget_text_content`. For legacy text, apply `wpautop` only when `filter` is nonempty. Apply shortcodes when `widget_text_content` has `do_shortcode` and the `widget_text` shortcode filter was not already present; apply `shortcode_unautop` first when auto-paragraphs are enabled.  
   **Evidence:** `wp-includes/widgets/class-wp-widget-text.php:285-319`

10. **Media sizing:** Before output, inject a max-width style into matching opening tags for `video`, `iframe`, `object`, and `embed`.  
    **Evidence:** `wp-includes/widgets/class-wp-widget-text.php:330-340`

11. **Domain entities:** Provide PostgreSQL persistence and REST API support for posts, pages, users, comments, categories, tags, media, widgets, and options.  
    **Evidence:** Target design decision

12. **REST API surface:** Expose `/wp-json/wp/v2/*`-compatible routes for the specified domain entities and a `/health` endpoint. Port the two existing PHP file-routed handlers to FastAPI and preserve their public API signatures and source-verified behavior. Verify their exact paths, methods, parameters, and request/response contracts from the legacy source; do not infer them from the route count.  
    **Evidence:** `matrix:2 route handlers`, `matrix:Endpoints (PHP (file-routed))`, target design decision

13. **Authentication and authorization:** Replace legacy WordPress cookie/nonce authentication with JWT Bearer authentication using PyJWT and passlib. Enforce role-based access control for protected operations.  
    **Evidence:** `matrix:Authentication`, target design decision

14. **PostgreSQL persistence:** Use PostgreSQL exclusively, accessed through SQLAlchemy and a PostgreSQL driver such as psycopg or asyncpg. Do not use MySQL or `wpdb`.  
    **Evidence:** Target design decision

15. **Parameterized database access:** Use parameterized queries for database access.  
    **Evidence:** Operator instruction

# Non-Functional Requirements

- The target runtime is Python 3.11 and the web framework is FastAPI.  
  **Evidence:** Target design decision
- PostgreSQL is the exclusive persistence store, accessed through SQLAlchemy and a PostgreSQL driver such as psycopg or asyncpg.  
  **Evidence:** Target design decision
- Preserve the two existing handlers’ public API signatures and source-verified behavior.  
  **Evidence:** `matrix:2 route handlers`, `matrix:Endpoints (PHP (file-routed))`
- Preserve the documented text-widget behaviors using ordinary Python application logic, without requiring PHP runtime mechanisms.  
  **Evidence:** `wp-includes/widgets/class-wp-widget-text.php:52-340`
- Use parameterized queries only.  
  **Evidence:** Operator instruction
- The analysis found no build tools or detected dependencies, and no database driver, database call, or schema file. PostgreSQL persistence is nevertheless required as a migration deliverable.  
  **Evidence:** `matrix:Dependencies`, `matrix:Database`, `context:Build tools`
- The scope is limited to the approved domain entities, compatible REST routes, `/health`, authentication and authorization, PostgreSQL persistence, the two source-verified handlers, and documented text-widget compatibility. Do not infer additional entities or features.  
  **Evidence:** Target design decision

# Data Model

The service must support the entities `Post`, `Page`, `User`, `Comment`, `Category`, `Tag`, `Media`, `Widget`, and `Option`, with PostgreSQL persistence and API support as specified above.

The supplied analysis and target decisions do not define entity fields, keys, constraints, or relationships. Do not infer those details from entity names. Establish them from the approved API contract and legacy source review before finalizing the schema.

The two existing handler contracts and route-level contracts must likewise be verified from the legacy source and approved target API design before implementation is finalized. No unsupported fields, relationships, routes, or handler behavior may be invented.

```mermaid
erDiagram
    POST
    PAGE
    USER
    COMMENT
    CATEGORY
    TAG
    MEDIA
    WIDGET
    OPTION
```

The diagram identifies only the required entity set; it does not imply unsupported relationships.

# Migration Constraints

- Replace **PHP (23)** with Python 3.11, FastAPI, and PostgreSQL.  
  **Evidence:** `matrix:PHP (23)`, target design decision
- Replace legacy WordPress cookie/nonce authentication with JWT Bearer authentication using PyJWT and passlib, together with role-based access control.  
  **Evidence:** `matrix:Authentication`, target design decision
- Use PostgreSQL exclusively through SQLAlchemy and a PostgreSQL driver such as psycopg or asyncpg; do not use MySQL or `wpdb`.  
  **Evidence:** Target design decision
- Port the two PHP file-routed handlers to FastAPI and preserve their public API signatures and behavior as verified from the legacy source. Do not invent handler details.  
  **Evidence:** `matrix:2 route handlers`, `matrix:Endpoints (PHP (file-routed))`
- Implement the specified domain entities and `/wp-json/wp/v2/*`-compatible routes, plus `/health`.  
  **Evidence:** Target design decision
- Preserve all text-widget behaviors listed in the business-rule dossier.  
  **Evidence:** `wp-includes/widgets/class-wp-widget-text.php:52-340`
- Use parameterized queries only.  
  **Evidence:** Operator instruction
- No existing database implementation, schema, database driver, or database calls were detected. PostgreSQL persistence and schema are migration deliverables.  
  **Evidence:** `matrix:Database`, `matrix:Database,None detected`
- No legacy data-transfer, backfill, or cutover requirement is specified in the supplied analysis or target decisions. Do not infer one; any such behavior requires an approved migration plan once source data and deployment details are identified.  
  **Evidence:** `matrix:Database,None detected`

# Open Questions

1. What are the two existing handlers’ exact paths, methods, parameters, and request/response contracts?  
   **Blocking:** No for scope approval; source verification is required before implementing those handlers.  
   **Needs:** Legacy source inspection and API contract review.

2. What fields, keys, constraints, and relationships are required for each domain entity?  
   **Blocking:** No for scope approval; required before the schema is finalized.  
   **Needs:** Approved target API contract and legacy source inspection.

3. What JWT issuer, audience, signing, key-management, expiration, refresh, and password-hashing settings apply?  
   **Blocking:** No for scope approval; required before deployment.  
   **Needs:** Target security configuration owner.

4. Which role names and permission mappings apply to protected operations?  
   **Blocking:** No for scope approval; required before authorization behavior is finalized.  
   **Needs:** Target security and product owners.

5. Which specific operations and query behavior are required for each `/wp-json/wp/v2/*` route?  
   **Blocking:** No for scope approval; required before route completeness can be verified.  
   **Needs:** Approved target API contract owner.

```prd-envelope
{"acceptance_criteria":[{"criterion":"Parent registration precedes hook registration, hooks register once, and preview scripts register only in preview mode.","evidence":["wp-includes/widgets/class-wp-widget-text.php:52-74"]},{"criterion":"Widget instances follow the documented legacy classification rules for visual, filter, text, newlines, HTML comments, and parser availability.","evidence":["wp-includes/widgets/class-wp-widget-text.php:90-125"]},{"criterion":"HTML classification applies the documented allowed-element, allowed-attribute, and empty-content rules.","evidence":["wp-includes/widgets/class-wp-widget-text.php:127-195"]},{"criterion":"Non-singular gallery processing assigns id -1 only when both id and include are empty; otherwise existing attributes remain unchanged.","evidence":["wp-includes/widgets/class-wp-widget-text.php:209-214"]},{"criterion":"Visual mode follows the documented enabling conditions and upgrades enabled instances in memory.","evidence":["wp-includes/widgets/class-wp-widget-text.php:235-245"]},{"criterion":"Visual-mode processing suppresses an existing widget_text do_shortcode filter temporarily and restores it at its original priority.","evidence":["wp-includes/widgets/class-wp-widget-text.php:253-257","wp-includes/widgets/class-wp-widget-text.php:325-328"]},{"criterion":"Rendering uses the queried object for singular views and null otherwise, restores prior context, and removes the gallery guard after processing.","evidence":["wp-includes/widgets/class-wp-widget-text.php:259-270","wp-includes/widgets/class-wp-widget-text.php:321-323"]},{"criterion":"Title and text default to empty strings and pass through their documented widget_title and widget_text processing behavior.","evidence":["wp-includes/widgets/class-wp-widget-text.php:230-236","wp-includes/widgets/class-wp-widget-text.php:283"]},{"criterion":"Text processing follows the documented visual-content, conditional auto-paragraph, shortcode, and shortcode_unautop rules.","evidence":["wp-includes/widgets/class-wp-widget-text.php:285-319"]},{"criterion":"Rendered output injects max-width styling into matching video, iframe, object, and embed opening tags.","evidence":["wp-includes/widgets/class-wp-widget-text.php:330-340"]},{"criterion":"The service provides PostgreSQL persistence and REST API support for posts, pages, users, comments, categories, tags, media, widgets, and options.","evidence":["target design decision"]},{"criterion":"The service exposes /wp-json/wp/v2-compatible routes and /health and ports the two existing file-routed handlers to FastAPI while preserving their source-verified public contracts.","evidence":["matrix:2 route handlers","matrix:Endpoints (PHP (file-routed))","target design decision"]},{"criterion":"Protected operations use JWT Bearer authentication with PyJWT and passlib and enforce role-based access control.","evidence":["matrix:Authentication","target design decision"]},{"criterion":"The service uses PostgreSQL exclusively through SQLAlchemy and a PostgreSQL driver such as psycopg or asyncpg.","evidence":["target design decision"]},{"criterion":"Database access uses parameterized queries only.","evidence":["operator instruction"]}],"open_questions":[{"question":"What are the two existing handlers’ exact paths, methods, parameters, and request/response contracts?","blocking":false,"needs":"Legacy source inspection and API contract review."},{"question":"What fields, keys, constraints, and relationships are required for each domain entity?","blocking":false,"needs":"Approved target API contract and legacy source inspection."},{"question":"What JWT issuer, audience, signing, key-management, expiration, refresh, and password-hashing settings apply?","blocking":false,"needs":"Target security configuration owner."},{"question":"Which role names and permission mappings apply to protected operations?","blocking":false,"needs":"Target security and product owners."},{"question":"Which specific operations and query behavior are required for each /wp-json/wp/v2/* route?","blocking":false,"needs":"Approved target API contract owner."}]}
```

## Tracked open questions

Answer at this gate with one line per question: `Q<n>: <answer>`. Only an explicit answer closes a question.

| ID | Question | Blocking | Status | Answer |
|---|---|---|---|---|
| Q1 | What authentication approach should replace See source? | yes | open |  |
| Q2 | What are the paths, methods, parameters, and request/response contracts of the two handlers to port? | yes | open |  |
| Q3 | What PostgreSQL data, if any, should the migration store, given that no database use or schema was detected? | yes | open |  |
| Q4 | What are the actual paths, methods, parameters, and request/response contracts of the two existing PHP handlers? | no | open |  |
| Q5 | What fields, keys, and relationships are required for the nine domain entities by the legacy source and target route contracts? | no | open |  |
| Q6 | What concrete role names and permission mappings are required for role-based access control? | yes | open |  |
| Q7 | Which exact paths, methods, parameters, response bodies, and status codes belong to the two legacy handlers? | no | open |  |
| Q8 | What field-level schema and relationships are required for each of the nine domain entities? | no | open |  |
| Q9 | Which JWT issuer, audience, signing algorithm, key-management, expiration, refresh, and password-hashing settings apply? | no | open |  |
| Q10 | Which role names and permissions apply to each protected operation? | no | open |  |
| Q11 | Which concrete CRUD and query operations are required for each /wp-json/wp/v2/* entity route? | no | open |  |
| Q12 | What are the two existing handlers’ exact paths, methods, parameters, and request/response contracts? | no | open |  |
| Q13 | What fields, keys, constraints, and relationships are required for each domain entity? | no | open |  |
| Q14 | What JWT issuer, audience, signing, key-management, expiration, refresh, and password-hashing settings apply? | no | open |  |
| Q15 | Which role names and permission mappings apply to protected operations? | no | open |  |
| Q16 | Which specific operations and query behavior are required for each /wp-json/wp/v2/* route? | no | open |  |


## Goal quality (advisory)
An unattended run holds at this gate while evidence or threshold is missing.
- evidence: no criterion says how it will be shown (a test, a measurement, an observable response)

## 🐟 EGM Goldfish Review

EGM Goldfish Review: CHANGES REQUESTED
Blocking findings: 11, Advisory findings: 9

Blocking Issues:
- [egm-design] [BLOCKING] **The API scope is not implementable as specified.** “`/wp-json/wp/v2/*`-compatible” does not identify routes
- [egm-design] [BLOCKING] **The data model is intentionally undefined.** The spec names nine entities but supplies no fields, keys, con
- [egm-design] [BLOCKING] **Authentication and authorization are underspecified for deployment.** JWT signing/key management, issuer an
- [egm-design] [BLOCKING] **The requested breadth is not supported by the source evidence.** The scan reports two PHP handlers, while t
- [egm-implementation-readiness] [BLOCKING] Entity schemas are undefined: fields, primary keys, constraints, and relationships are explicitly deferred. P
- [egm-implementation-readiness] [BLOCKING] Route contracts are undefined. The specification requires `/wp-json/wp/v2/*`-compatible routes but does not i
- [egm-implementation-readiness] [BLOCKING] The two legacy handler contracts are unknown. Source inspection and API-contract approval are prerequisites, 
- [egm-implementation-readiness] [BLOCKING] Authentication and authorization are not implementable as specified: JWT settings, password-hashing policy, r
- [egm-implementation-readiness] [BLOCKING] Text-widget compatibility lacks executable definitions for the WordPress processing mechanisms it references,
- [egm-implementation-readiness] [BLOCKING] The parser-availability rule is not actionable in the target stack: it refers to whether `DOMDocument` is ava

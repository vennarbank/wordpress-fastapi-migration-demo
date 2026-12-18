# Migration Runbook (generated)

Source: /app/workspace/workspace_job-273bdebd/wp_customize

Target stack: Python 3.11 + FastAPI + PostgreSQL

## Endpoint parity (deterministic scan)
Parity: 0 matched, 2 missing, 5 new (legacy total 2)

Legacy routes with no generated counterpart:
- GET /wp-includes/class-wp-customize-manager.php
- POST /wp-includes/class-wp-customize-manager.php
Routes new in the generated app:
- GET /health
- GET /wp-json/wp/v2/customize/available-items
- GET /wp-json/wp/v2/customize/search
- GET /wp/v2/customize/available-items
- GET /wp/v2/customize/search

## Open questions from the PRD (resolve before cutover)
- Which exact legacy paths, HTTP methods, request fields, response fields, and status codes belong to each of the five detected route handlers?
- Which JWT claims, token lifetime, signing-key rotation policy, password hashing parameters, and role-to-capability mapping should production use?
- Which additional legacy fields must be retained for import or backward compatibility beyond the fields required by the compatible API?
- What are the exact legacy paths, methods, request fields, response fields, and status codes for the five detected route handlers?
- What production JWT claims, token lifetime, signing-key rotation policy, password-hashing parameters, and role-to-capability mapping are required?
- Which additional legacy fields, if any, must be retained for import or backward compatibility?
- What are the individual legacy paths and contracts for the five detected route handlers, and which of them must be preserved beyond the specified core API?
- Which fields and relationships for the named entities must be retained for migration or compatibility beyond what the /wp-json/wp/v2 compatibility requirement establishes?
- What production JWT claims, issuer/audience policy, token lifetime, signing-key rotation policy, password-hashing parameters, and role-to-capability mapping are required?
- What exact resource methods, fields, filters, and response representations are required for each core resource?

## Business rules to verify post-cutover
## Customizer manager

- Constructor merges defaults for `changeset_uuid`, `theme`, `messenger_channel`, `settings_previewed`, `autosaved`, and `branching`; if `changeset_uuid` is absent, it generates one with `wp_generate_uuid4()`. [wp-includes/class-wp-customize-manager.php:262-272]
- Theme resolution falls back to `$_REQUEST['customize_theme']`, then deprecated `$_REQUEST['theme']`; request values are unslashed. [wp-includes/class-wp-customize-manager.php:274-283]
- Messenger channel falls back to `$_REQUEST['customize_messenger_channel']`, which is unslashed and passed through `sanitize_key()`. [wp-includes/class-wp-customize-manager.php:285-287]
- The selected theme is accepted only when `validate_file( $args['theme'] )` returns `0`; otherwise, the active/default theme is used. [wp-includes/class-wp-customize-manager.php:294-297]
- `settings_previewed`, `autosaved`, and `branching` are converted to booleans when provided. [wp-includes/class-wp-customize-manager.php:299-303]
- Default state is previewing disabled, autosave disabled, changeset branching enabled, settings preview enabled, and only `nav_menus` initially listed as a core component. [wp-includes/class-wp-customize-manager.php:47-47; wp-includes/class-wp-customize-manager.php:103-103; wp-includes/class-wp-customize-manager.php:183-199]
- The widgets component is omitted for block themes; otherwise, it is added to the component list. [wp-includes/class-wp-customize-manager.php:289-292]
- Core components are filtered through `customize_loaded_components`; selective refresh is always instantiated, while widgets and nav menus are instantiated only when their component names remain enabled. [wp-includes/class-wp-customize-manager.php:344-372]
- The constructor registers `setup_theme` and `wp_loaded` lifecycle callbacks. [wp-includes/class-wp-customize-manager.php:374-375]
- Cron execution is disabled during the Customizer by removing the `init`/`wp_cron` action. [wp-includes/class-wp-customize-manager.php:377-378]
- Core and update-check initialization is disabled while rendering controls by removing the `_maybe_update_core` `admin_init` action. [wp-includes/class-wp-customize-manager.php:380-382]

## Navigation menus

- The constructor stores the manager and captures current nav-menu locations before any theme-switch processing. [wp-includes/class-wp-customize-nav-menus.php:45-47]
- Registration, dynamic-setting, and created-post hooks are always registered; AJAX, nonce, script, preview, and selective-refresh hooks are skipped when the current user lacks `edit_theme_options`. [wp-includes/class-wp-customize-nav-menus.php:49-72]
- The `customize-menus` nonce is added under the `customize-menus` key. [wp-includes/class-wp-customize-nav-menus.php:82-85]
- Available-items AJAX requests require the `customize-menus` nonce and `edit_theme_options`; unauthorized users receive `-1`. [wp-includes/class-wp-customize-nav-menus.php:94-99]
- Available-items requests accept either an array of `item_types` or legacy `type`/`object` fields; missing type/object data returns `nav_menus_missing_type_or_object_parameter`. [wp-includes/class-wp-customize-nav-menus.php:101-113]
- Each requested item type must have non-empty `type` and `object`; both are sanitized with `sanitize_key()`, and page numbers default to `0` and are converted with `absint()`. [wp-includes/class-wp-customize-nav-menus.php:115-122]
- Item-query errors are returned as JSON errors; successful results are keyed by the original `type:object` pair and returned under `items`. [wp-includes/class-wp-customize-nav-menus.php:123-129]
- Post-type queries reject unregistered post types with `nav_menus_invalid_post_type`. [wp-includes/class-wp-customize-nav-menus.php:146-150]
- On the first page of page results, the configured front page, posts page, and published privacy-policy page are prioritized and excluded from normal query results. [wp-includes/class-wp-customize-nav-menus.php:152-193]
- If no static front page is configured, a synthetic `Home` custom-link item is added using `home_url()`. [wp-includes/class-wp-customize-nav-menus.php:158-175]
- On the first page, non-`post` post types with archives receive an archive-link item before posts. [wp-includes/class-wp-customize-nav-menus.php:194-205]
- First-page results prepend matching posts listed in the `nav_menus_created_posts` setting. [wp-includes/class-wp-customize-nav-menus.php:208-217]
- Post results are limited to 10 items, offset by `10 * page`, and sorted by date descending; prioritized page IDs are excluded from the query. [wp-includes/class-wp-customize-nav-menus.php:219-235]
- Untitled posts are labeled `#ID (no title)`; post titles and taxonomy names are HTML-entity-decoded before response construction. [wp-includes/class-wp-customize-nav-menus.php:238-261; wp-includes/class-wp-customize-nav-menus.php:284-295]
- Taxonomy queries return up to 10 terms, offset by `10 * page`, ordered by term count descending, and propagate `WP_Error` results. [wp-includes/class-wp-customize-nav-menus.php:263-282]
- Available menu items are passed through `customize_nav_menu_available_items` before returning. [wp-includes/class-wp-customize-nav-menus.php:299-311]
- Search AJAX requests require the `customize-menus` nonce and `edit_theme_options`; missing search text returns `nav_menus_missing_search_parameter`. [wp-includes/class-wp-customize-nav-menus.php:321-330]
- Search page numbers are converted with `absint()` and forced to at least `1`; search text is unslashed and sanitized with `sanitize_text_field()`. [wp-includes/class-wp-customize-nav-menus.php:332-343]
- Empty search results return a `No results found.` JSON error; non-empty results are returned under `items`. [wp-includes/class-wp-customize-nav-menus.php:345-349]

## Widgets

- Core widget ID bases are explicitly enumerated, including archives, calendar, categories, media widgets, navigation menus, posts, RSS, search, taxonomy, and text widgets. [wp-includes/class-wp-customize-widgets.php:30-54]
- Dynamic widget setting IDs are recognized as either `widget_<id_base>[<number>]` or `sidebars_widgets[<sidebar_id>]`. [wp-includes/class-wp-customize-widgets.php:82-91]
- The constructor always registers dynamic-setting, widget initialization, and Customizer registration hooks; additional preview, AJAX-supporting, control, nonce, rendering, and selective-refresh hooks are skipped unless the user can `edit_theme_options`. [wp-includes/class-wp-customize-widgets.php:100-131]
- Selective refresh support returns an empty mapping unless the theme supports `customize-selective-refresh-widgets`. [wp-includes/class-wp-customize-widgets.php:146-150]
- When supported, each registered widget is marked refreshable only if its `widget_options['customize_selective_refresh']` value is non-empty; the mapping is cached. [wp-includes/class-wp-customize-widgets.php:151-157]
- A widget is selectively refreshable only when its ID base maps to a non-empty support value. [wp-includes/class-wp-customize-widgets.php:161-171]
- Setting-type detection caches matches and returns the first matching type from the configured widget/sidebar ID patterns; unmatched IDs return `null`. [wp-includes/class-wp-customize-widgets.php:181-194]
- `register_settings()` discovers widget-related IDs from unsanitized Customizer post values and also adds the setting for an `update-widget` AJAX request with a `widget-id`. [wp-includes/class-wp-customize-widgets.php:202-214]
- Discovered widget setting IDs are deduplicated before dynamic settings are added; settings are previewed only when the manager reports that settings should be previewed. [wp-includes/class-wp-customize-widgets.php:214-220]
- Missing POST values return the supplied default; present values are returned after `wp_unslash()`. [wp-includes/class-wp-customize-widgets.php:248-254]
- Theme-switch sidebar overriding is skipped during AJAX requests or when the previewed theme is already active. [wp-includes/class-wp-customize-wi

## Integration contract
23 endpoint(s) documented, 0 WireMock stub(s) shipped under wiremock/mappings/, 3 external dependenc(ies). Full contract (including the data-migration section): docs/integration_contract.md in the job artifacts.

## Verification status
See bom.json (conformance gates, scans, approvals) next to this tree.

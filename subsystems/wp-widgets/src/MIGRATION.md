# Migration Runbook (generated)

Source: /app/workspace/workspace_job-273bdebd/wp_widgets

Target stack: Python 3.11 + FastAPI + PostgreSQL

## Endpoint parity (deterministic scan)
Parity: 0 matched, 3 missing, 1 new (legacy total 3)

Legacy routes with no generated counterpart:
- GET /wp-includes/class-wp-widget.php
- GET /wp-includes/widgets/class-wp-widget-text.php
- POST /wp-includes/class-wp-widget.php
Routes new in the generated app:
- GET /health

## Open questions from the PRD (resolve before cutover)
- What authentication approach should replace See source?
- What are the paths, methods, parameters, and request/response contracts of the two handlers to port?
- What PostgreSQL data, if any, should the migration store, given that no database use or schema was detected?
- What are the actual paths, methods, parameters, and request/response contracts of the two existing PHP handlers?
- What fields, keys, and relationships are required for the nine domain entities by the legacy source and target route contracts?
- What concrete role names and permission mappings are required for role-based access control?
- Which exact paths, methods, parameters, response bodies, and status codes belong to the two legacy handlers?
- What field-level schema and relationships are required for each of the nine domain entities?
- Which JWT issuer, audience, signing algorithm, key-management, expiration, refresh, and password-hashing settings apply?
- Which role names and permissions apply to each protected operation?
- Which concrete CRUD and query operations are required for each /wp-json/wp/v2/* entity route?
- What are the two existing handlers’ exact paths, methods, parameters, and request/response contracts?
- What fields, keys, constraints, and relationships are required for each domain entity?
- What JWT issuer, audience, signing, key-management, expiration, refresh, and password-hashing settings apply?
- Which role names and permission mappings apply to protected operations?
- Which specific operations and query behavior are required for each /wp-json/wp/v2/* route?

## Business rules to verify post-cutover
## wp-includes/widgets/class-wp-widget-text.php

- Widget registration runs the parent registration first, then registers its hooks only once; preview scripts are hooked only in preview mode. [wp-includes/widgets/class-wp-widget-text.php:52-74]
- An instance is legacy if `visual` is set and false; otherwise it is non-legacy when `filter` is `content` or the text is empty. [wp-includes/widgets/class-wp-widget-text.php:90-105]
- For remaining instances, legacy mode applies when auto-paragraphs are disabled and trimmed text contains a newline, when text contains an HTML comment, or when `DOMDocument` is unavailable. [wp-includes/widgets/class-wp-widget-text.php:107-125]
- Otherwise, content is legacy if parsing finds an element outside the allowed set (`strong`, `em`, `b`, `i`, `u`, `s`, `ul`, `ol`, `li`, `hr`, `abbr`, `acronym`, `code`, `dfn`, `a`, `img`), a non-exempt element with empty trimmed text, or an unrecognized attribute. `a` permits `href`; `img` permits `src` and `alt`; `img`, `hr`, and `iframe` are exempt from the empty-content check. [wp-includes/widgets/class-wp-widget-text.php:127-195]
- On non-singular views, gallery shortcode attributes are assigned `id = -1` only if both `id` and `include` are empty; existing attributes are returned otherwise. [wp-includes/widgets/class-wp-widget-text.php:209-214]
- Visual mode is enabled by nonempty `visual` and `filter`, or by the legacy `filter = content` marker; enabled instances are upgraded in-memory to `filter = true` and `visual = true`. [wp-includes/widgets/class-wp-widget-text.php:235-245]
- For visual mode, an existing `do_shortcode` filter on `widget_text` is temporarily removed and later restored at its original priority. [wp-includes/widgets/class-wp-widget-text.php:253-257] [wp-includes/widgets/class-wp-widget-text.php:325-328]
- During rendering, the global post is set to the queried object for singular views and to `null` otherwise, then restored; the gallery-attribute guard is installed for content processing and removed afterward. [wp-includes/widgets/class-wp-widget-text.php:259-270] [wp-includes/widgets/class-wp-widget-text.php:321-323]
- The title defaults to an empty string and passes through `widget_title`; text defaults to an empty string and passes through `widget_text`. [wp-includes/widgets/class-wp-widget-text.php:230-236] [wp-includes/widgets/class-wp-widget-text.php:283]
- Visual-mode text passes through `widget_text_content`. Legacy text gets `wpautop` only when `filter` is nonempty; it gets shortcodes when `widget_text_content` has `do_shortcode` and the `widget_text` shortcode filter was not already present, with `shortcode_unautop` applied first when auto-paragraphs are enabled. [wp-includes/widgets/class-wp-widget-text.php:285-319]
- The rendered text has a max-width style injected into matching `video`, `iframe`, `object`, and `embed` opening tags before output. [wp-includes/widgets/class-wp-widget-text.php:330-340]

## Integration contract
46 endpoint(s) documented, 0 WireMock stub(s) shipped under wiremock/mappings/, 3 external dependenc(ies). Full contract (including the data-migration section): docs/integration_contract.md in the job artifacts.

## Verification status
See bom.json (conformance gates, scans, approvals) next to this tree.

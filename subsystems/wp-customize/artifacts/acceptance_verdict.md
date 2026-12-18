FAIL: Theme resolution omits unslashing, and navigation-menu initialization hook registration is not demonstrated.
- Customizer initialization preserves all documented defaults, input precedence, validation, component selection, lifecycle callbacks, and disabled actions.: not met — `customize_args` represents defaults, components, callbacks, and disabled actions, but theme request values are used without unslashing, and component filtering/selection is not implemented.
- Navigation-menu initialization registers hooks and enforces the documented nonce and edit_theme_options authorization behavior.: not met — the API endpoints check nonce and `edit_theme_options`, but no initialization or hook registration is shown, and nonce creation under the `customize-menus` key is not demonstrated.

FAIL: Available-item results are stubbed empty and menu search never returns non-empty results.
- Available-item requests validate inputs and return all documented post, taxonomy, prioritization, pagination, decoding, error, and filtering results.: not met — `available_items` returns `{"items": { ...: []}}` for every valid request and does not implement post/taxonomy queries, prioritization, pagination, decoding, filtering, or query errors.
- Menu search rejects missing input, normalizes page and search values, and returns the documented empty and non-empty result responses.: not met — missing input is rejected and `menu_search_values` normalizes values, but `menu_search` unconditionally raises `404 No results found.` for every non-empty search instead of returning documented result responses.

FAIL: The evidence does not demonstrate the required widget hooks, selective-refresh mapping, caching, theme switching, option filtering, control initialization, or registration timing behavior.

- Widget setting recognition, hook registration, selective-refresh mapping, discovery, deduplication, caching, and POST-value handling match the documented behavior.: not met — Only basic widget pattern recognition, discovery, deduplication, and recursive POST unslashing are shown; hook registration, selective-refresh mapping, and caching are missing.
- Widget theme switching, option filtering, control initialization, and registration timing match the documented behavior.: not met — No implementation or tests for widget theme switching, option filtering, control initialization, or registration timing are shown.

FAIL: Selective-refresh behavior and all five route handlers are not demonstrated by the provided diff.

- Selective-refresh requests enforce all documented validation, authorization, rendering, error, cleanup, export, and setting-validation rules.: not met — The diff provides no selective-refresh request handler or evidence for rendering, cleanup, export, or setting-validation rules.
- The service exposes the specified WordPress-compatible resources and the health endpoint.: met — `app.py` defines `/health` and WordPress-compatible resource routes for posts, pages, users, comments, categories, tags, media, widgets, and options under both `/wp-json/wp/v2/...` and `/wp/v2/...`.
- All five detected route handlers are ported to FastAPI routing without changing verified public API signatures.: not met — The shown diff demonstrates only the `available_items` and `menu_search` handlers; it does not demonstrate all five detected handlers.
- Protected API operations accept JWT Bearer authentication implemented with PyJWT/passlib and enforce role-based authorization including the edit_theme_options capability mapping.: met — `legacy.py` uses PyJWT and passlib, maps administrator/editor roles to `edit_theme_options`, and `app.py` enforces that capability through `_theme_editor` and the available-items authorization check.

FAIL: The evidence only verifies PostgreSQL engine configuration; it does not demonstrate that all database access uses PostgreSQL and parameterized queries.
- All database access uses PostgreSQL and parameterized queries.: not met — The shown evidence tests rejection of SQLite and PostgreSQL engine selection, but provides no evidence that all database access uses PostgreSQL or that queries are parameterized.
## Endpoint parity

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

## Integration contract

## 1. Integration contract

All endpoints below are defined by the generated `app.py`.

| Method | Path | Request shape | Response shape |
|---|---|---|---|
| GET | `/health` | No parameters | `{"status": "ok"}` |
| GET | `/wp-json/wp/v2/posts` | No parameters | JSON array, currently always `[]` |
| GET | `/wp/v2/posts` | No parameters | JSON array, currently always `[]` |
| GET | `/wp-json/wp/v2/pages` | No parameters | JSON array, currently always `[]` |
| GET | `/wp/v2/pages` | No parameters | JSON array, currently always `[]` |
| GET | `/wp-json/wp/v2/users` | No parameters | JSON array, currently always `[]` |
| GET | `/wp/v2/users` | No parameters | JSON array, currently always `[]` |
| GET | `/wp-json/wp/v2/comments` | No parameters | JSON array, currently always `[]` |
| GET | `/wp/v2/comments` | No parameters | JSON array, currently always `[]` |
| GET | `/wp-json/wp/v2/categories` | No parameters | JSON array, currently always `[]` |
| GET | `/wp/v2/categories` | No parameters | JSON array, currently always `[]` |
| GET | `/wp-json/wp/v2/tags` | No parameters | JSON array, currently always `[]` |
| GET | `/wp/v2/tags` | No parameters | JSON array, currently always `[]` |
| GET | `/wp-json/wp/v2/media` | No parameters | JSON array, currently always `[]` |
| GET | `/wp/v2/media` | No parameters | JSON array, currently always `[]` |
| GET | `/wp-json/wp/v2/widgets` | No parameters | JSON array, currently always `[]` |
| GET | `/wp/v2/widgets` | No parameters | JSON array, currently always `[]` |
| GET | `/wp-json/wp/v2/options` | No parameters | JSON array, currently always `[]` |
| GET | `/wp/v2/options` | No parameters | JSON array, currently always `[]` |
| GET | `/wp-json/wp/v2/customize/available-items` | Optional query parameters: `item_types` as repeated structured values, `type`, `object`, and `page`; optional `X-Customize-Nonce` or `X-Customize-Menus-Nonce` header; bearer authorization may be supplied | `-1` when capability/nonce validation fails; otherwise `{"items": {"<type>:<object>": []}}`; invalid type/object input returns HTTP 400 |
| GET | `/wp/v2/customize/available-items` | Same as the `/wp-json` alias | Same as the `/wp-json` alias |
| GET | `/wp-json/wp/v2/customize/search` | Query parameters: optional `search`, `page` defaulting to `"1"`; `X-Customize-Menus-Nonce` header; bearer authorization required with `edit_theme_options` | Valid nonce and search with no results returns HTTP 404, detail `"No results found."`; missing search returns HTTP 400; failed capability or nonce checks return HTTP 403 |
| GET | `/wp/v2/customize/search` | Same as the `/wp-json` alias | Same as the `/wp-json` alias |

The generated source does not define POST handlers, entity-by-ID handlers, mutation routes, pagination responses, or PostgreSQL-backed responses.

## 2. Parity gaps

Both legacy routes are missing from the generated application:

- `GET /wp-includes/class-wp-customize-manager.php`
- `POST /wp-includes/class-wp-customize-manager.php`

The parity matrix marks both as missing. Neither the matrix nor the supplied analysis explicitly states that either route was deliberately retired. Therefore, they are migration gaps that must be resolved before delivery, or explicitly approved for retirement by the migration owner.

The generated customization endpoints implement only a small subset of the extracted legacy navigation-menu behavior. The supplied parity table does not classify these as separate route gaps, but the following legacy behaviors are not represented by the shown code: database-backed item lookup, post-type validation, prioritized pages, archives, created posts, taxonomy results, item filters, search-result retrieval, and the broader Customizer manager, widgets, and selective-refresh lifecycle.

## 3. External dependencies

The generated code imports these kept legacy modules:

- `legacy.bearer_capabilities`
  - Used to parse and validate bearer tokens.
  - This is an in-process Python module call, not an HTTP service; no WireMock stub is applicable.
- `legacy.menu_request_types`
  - Used to normalize available-item request types.
  - This is an in-process Python module call; no WireMock stub is applicable.
- `legacy.menu_search_values`
  - Used to validate search input and page values.
  - This is an in-process Python module call; no WireMock stub is applicable.

No third-party HTTP service is called by the shown generated code. PostgreSQL is named as the target database, but the shown code contains no PostgreSQL driver, SQLAlchemy setup, connection, query, or persistence call. Consequently, there are no external HTTP dependencies and no WireMock mappings to emit.

The JWT design mentioned in the review note is not implemented in the shown source: token parsing is delegated to `legacy.bearer_capabilities`, and `PyJWT`/`passlib` are not imported.

## 4. Data migration

A PostgreSQL migration is required before the generated resource endpoints can serve migrated data. The shown application currently returns empty arrays and has no database integration.

Required migration steps:

1. Create PostgreSQL tables for the target entities: posts, pages, users, comments, categories, tags, media, widgets, and options.
2. Preserve legacy WordPress identifiers in dedicated legacy-ID columns or use them as stable primary keys where compatible.
3. Migrate users before authors, comments, and other user-referencing records.
4. Migrate posts/pages and their metadata before comments, taxonomy relationships, media references, widgets, and options.
5. Convert WordPress serialized values and PHP-specific boolean/integer conventions into PostgreSQL-compatible typed columns or JSONB.
6. Preserve publication status, timestamps, parent relationships, menu-related metadata, widget settings, and option names.
7. Rebuild foreign keys and indexes after loading data, then validate row counts, identifier mappings, orphan references, and representative API responses.
8. Use parameterized SQL exclusively during extraction, transformation, validation, and loading.

No ETL implementation or schema definition exists in the supplied generated source.

```integration-envelope
{"endpoints":[{"method":"GET","path":"/health","request":"No parameters","response":"{\"status\":\"ok\"}"},{"method":"GET","path":"/wp-json/wp/v2/posts","request":"No parameters","response":"JSON array, currently []"},{"method":"GET","path":"/wp/v2/posts","request":"No parameters","response":"JSON array, currently []"},{"method":"GET","path":"/wp-json/wp/v2/pages","request":"No parameters","response":"JSON array, currently []"},{"method":"GET","path":"/wp/v2/pages","request":"No parameters","response":"JSON array, currently []"},{"method":"GET","path":"/wp-json/wp/v2/users","request":"No parameters","response":"JSON array, currently []"},{"method":"GET","path":"/wp/v2/users","request":"No parameters","response":"JSON array, currently []"},{"method":"GET","path":"/wp-json/wp/v2/comments","request":"No parameters","response":"JSON array, currently []"},{"method":"GET","path":"/wp/v2/comments","request":"No parameters","response":"JSON array, currently []"},{"method":"GET","path":"/wp-json/wp/v2/categories","request":"No parameters","response":"JSON array, currently []"},{"method":"GET","path":"/wp/v2/categories","request":"No parameters","response":"JSON array, currently []"},{"method":"GET","path":"/wp-json/wp/v2/tags","request":"No parameters","response":"JSON array, currently []"},{"method":"GET","path":"/wp/v2/tags","request":"No parameters","response":"JSON array, currently []"},{"method":"GET","path":"/wp-json/wp/v2/media","request":"No parameters","response":"JSON array, currently []"},{"method":"GET","path":"/wp/v2/media","request":"No parameters","response":"JSON array, currently []"},{"method":"GET","path":"/wp-json/wp/v2/widgets","request":"No parameters","response":"JSON array, currently []"},{"method":"GET","path":"/wp/v2/widgets","request":"No parameters","response":"JSON array, currently []"},{"method":"GET","path":"/wp-json/wp/v2/options","request":"No parameters","response":"JSON array, currently []"},{"method":"GET","path":"/wp/v2/options","request":"No parameters","response":"JSON array, currently []"},{"method":"GET","path":"/wp-json/wp/v2/customize/available-items","request":"Optional item_types, type, object, page query parameters; optional X-Customize-Nonce or X-Customize-Menus-Nonce header; bearer authorization may be supplied","response":"-1 or {\"items\":{\"<type>:<object>\":[]}}; invalid input returns HTTP 400"},{"method":"GET","path":"/wp/v2/customize/available-items","request":"Same as /wp-json/wp/v2/customize/available-items","response":"Same as /wp-json/wp/v2/customize/available-items"},{"method":"GET","path":"/wp-json/wp/v2/customize/search","request":"Optional search and page query parameters; X-Customize-Menus-Nonce header; bearer authorization with edit_theme_options required","response":"Successful requests with no results return HTTP 404; missing search returns HTTP 400; failed checks return HTTP 403"},{"method":"GET","path":"/wp/v2/customize/search","request":"Same as /wp-json/wp/v2/customize/search","response":"Same as /wp-json/wp/v2/customize/search"}],"stubs":[],"external_dependencies":["legacy.bearer_capabilities (in-process module)","legacy.menu_request_types (in-process module)","legacy.menu_search_values (in-process module)"]}
```
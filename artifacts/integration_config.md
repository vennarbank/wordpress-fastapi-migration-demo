## Endpoint parity

Parity: 0 matched, 94 missing, 5 new (legacy total 94)

Legacy routes with no generated counterpart:
- GET /wp-activate.php
- GET /wp-admin/admin-ajax.php
- GET /wp-admin/admin-post.php
- GET /wp-admin/async-upload.php
- GET /wp-admin/authorize-application.php
- GET /wp-admin/customize.php
- GET /wp-admin/edit-comments.php
- GET /wp-admin/edit-tags.php
- GET /wp-admin/edit.php
- GET /wp-admin/includes/class-wp-comments-list-table.php
- GET /wp-admin/includes/class-wp-importer.php
- GET /wp-admin/includes/class-wp-links-list-table.php
- GET /wp-admin/includes/class-wp-media-list-table.php
- GET /wp-admin/includes/class-wp-ms-sites-list-table.php
- GET /wp-admin/includes/class-wp-ms-themes-list-table.php
- GET /wp-admin/includes/class-wp-ms-users-list-table.php
- GET /wp-admin/includes/class-wp-plugin-install-list-table.php
- GET /wp-admin/includes/class-wp-plugins-list-table.php
- GET /wp-admin/includes/class-wp-posts-list-table.php
- GET /wp-admin/includes/class-wp-terms-list-table.php
- GET /wp-admin/includes/class-wp-theme-install-list-table.php
- GET /wp-admin/includes/class-wp-themes-list-table.php
- GET /wp-admin/includes/class-wp-users-list-table.php
- GET /wp-admin/link-add.php
- GET /wp-admin/link-manager.php
- GET /wp-admin/link.php
- GET /wp-admin/maint/repair.php
- GET /wp-admin/media-new.php
- GET /wp-admin/media-upload.php
- GET /wp-admin/ms-delete-site.php
- GET /wp-admin/my-sites.php
- GET /wp-admin/nav-menus.php
- GET /wp-admin/network/edit.php
- GET /wp-admin/network/site-new.php
- GET /wp-admin/network/site-settings.php
- GET /wp-admin/network/site-themes.php
- GET /wp-admin/network/site-users.php
- GET /wp-admin/network/sites.php
- GET /wp-admin/network/themes.php
- GET /wp-admin/network/user-new.php
Routes new in the generated app:
- GET /health
- GET /wp-json/wp/v2/users
- POST /auth/token
- POST /wp-json/wp/v2/customizer/header-image
- POST /wp-json/wp/v2/users

## Integration contract

## 1. Integration contract

The generated code defines five explicit endpoints and CRUD routes for eight entity kinds (`posts`, `pages`, `comments`, `categories`, `tags`, `media`, `widgets`, `options`). The `item_id` parameter is an integer. Requests and responses below are derived from the shown handlers and models; where the source does not declare a response schema, the response is described as the returned value.

| Method | Path | Request shape | Response shape |
|---|---|---|---|
| GET | `/health` | No body or parameters. | `{"status": "ok"}` |
| POST | `/auth/token` | OAuth2 password form fields: `username`, `password`. | `{"access_token": string, "token_type": "bearer"}` |
| POST | `/wp-json/wp/v2/users` | JSON `{"username": string (1–60 chars), "password": string (at least 8 chars)}`. Administrator authorization required. | 201: `{"id": integer, "username": string, "role": string}`. Duplicate username: 409. |
| GET | `/wp-json/wp/v2/users` | No body or parameters. Administrator authorization required. | Array of `{"id": integer, "username": string, "role": string}`. |
| POST | `/wp-json/wp/v2/customizer/header-image` | JSON `{"attachment_id": integer > 0}`. Editor or administrator authorization required. | `{"attachment_id": integer, "url": string}` for the validated media image. |
| GET | `/wp-json/wp/v2/{kind}` | For each listed kind: `posts`, `pages`, `comments`, `categories`, `tags`, `media`, `widgets`, `options`. No body. Editor or administrator authorization required. | Array of content objects: `{"id": integer, "title": string, "content": string, "status": string, ...extra fields}`. |
| POST | `/wp-json/wp/v2/{kind}` | For each listed kind. JSON `title` (default `""`), `content` (default `""`), `status` (default `"draft"`); extra fields are allowed. Editor or administrator authorization required. | 201: content object `{"id": integer, "title": string, "content": string, "status": string, ...extra fields}`. |
| GET | `/wp-json/wp/v2/{kind}/{item_id}` | Integer `item_id`; no body. | Content object `{"id": integer, "title": string, "content": string, "status": string, ...extra fields}`; 404 if not found. |
| PUT, PATCH | `/wp-json/wp/v2/{kind}/{item_id}` | Integer `item_id`; JSON fields may include `title`, `content`, `status`, and extra fields. Editor or administrator authorization required. | Updated content object `{"id": integer, "title": string, "content": string, "status": string, ...extra fields}`; 404 if not found. |
| DELETE | `/wp-json/wp/v2/{kind}/{item_id}` | Integer `item_id`; no body. Administrator authorization required. | 204 with empty body; 404 if not found. |

No response schema is declared for framework-generated validation or authorization errors beyond the explicit HTTP errors described above.

## 2. Parity gaps

The parity table reports 94 legacy routes missing, 0 matched, and 5 new routes. The supplied missing-route list contains only 40 entries, ending at `GET /wp-admin/network/user-new.php`; the remaining missing routes are not enumerated. No supplied analysis or parity row says any missing route was deliberately retired. Therefore, the listed routes and the unenumerated remainder of the 94 missing routes are migration gaps that must be resolved or explicitly retired before delivery. The extracted rules also describe legacy REST behavior for widgets, abilities, application passwords, attachments, autosaves, and block-directory search, but those routes are not present in the generated source shown.

## 3. External dependencies

- **Database** (kept legacy module; generated code uses SQLAlchemy with a PostgreSQL target): user and content persistence, including customizer header-image settings. WireMock is not an appropriate stub for the database dependency; use an isolated PostgreSQL test database or a database test double. No valid WireMock mapping can make the generated SQLAlchemy persistence calls work.
- **Third-party services:** none are called by the generated code shown.

No WireMock mappings are emitted: the only kept external system is a database, and no third-party HTTP service is shown.

## 4. Data migration

A legacy-to-PostgreSQL migration is needed. The supplied context identifies the legacy store as MySQL and the target as PostgreSQL, but provides no legacy schema or concrete field mappings. Before delivery, define and run an ETL that transfers legacy users and each supported content family into the `users` and `content` tables, preserving IDs where required, mapping roles and passwords safely, and translating legacy content fields into `title`, `content`, `status`, and `extra`. Migrate the customizer header-image setting into an `options` content row and verify referenced media IDs and URLs against migrated media. Validate row counts, uniqueness, and referential consistency before cutover. Exact SQL and field-by-field transforms cannot be specified from the supplied source.

```integration-envelope
{"endpoints":[{"method":"GET","path":"/health","request":"No body or parameters.","response":"{\"status\":\"ok\"}"},{"method":"POST","path":"/auth/token","request":"OAuth2 password form fields username and password.","response":"{\"access_token\":\"string\",\"token_type\":\"bearer\"}"},{"method":"POST","path":"/wp-json/wp/v2/users","request":"JSON {\"username\":\"string (1–60 chars)\",\"password\":\"string (at least 8 chars)\"}; administrator authorization required.","response":"201: {\"id\":\"integer\",\"username\":\"string\",\"role\":\"string\"}; duplicate username returns 409."},{"method":"GET","path":"/wp-json/wp/v2/users","request":"No body or parameters; administrator authorization required.","response":"Array of {\"id\":\"integer\",\"username\":\"string\",\"role\":\"string\"}."},{"method":"POST","path":"/wp-json/wp/v2/customizer/header-image","request":"JSON {\"attachment_id\":\"integer > 0\"}; editor or administrator authorization required.","response":"{\"attachment_id\":\"integer\",\"url\":\"string\"}."},{"method":"GET","path":"/wp-json/wp/v2/{kind}","request":"For kind posts, pages, comments, categories, tags, media, widgets, or options; no body; editor or administrator authorization required.","response":"Array of content objects {\"id\":\"integer\",\"title\":\"string\",\"content\":\"string\",\"status\":\"string\",...extra fields}."},{"method":"POST","path":"/wp-json/wp/v2/{kind}","request":"For kind posts, pages, comments, categories, tags, media, widgets, or options; JSON title (default empty string), content (default empty string), status (default draft); extra fields allowed; editor or administrator authorization required.","response":"201: content object {\"id\":\"integer\",\"title\":\"string\",\"content\":\"string\",\"status\":\"string\",...extra fields}."},{"method":"GET","path":"/wp-json/wp/v2/{kind}/{item_id}","request":"For kind posts, pages, comments, categories, tags, media, widgets, or options; integer item_id; no body.","response":"Content object {\"id\":\"integer\",\"title\":\"string\",\"content\":\"string\",\"status\":\"string\",...extra fields}; 404 if not found."},{"method":"PUT","path":"/wp-json/wp/v2/{kind}/{item_id}","request":"For kind posts, pages, comments, categories, tags, media, widgets, or options; integer item_id; JSON may include title, content, status, and extra fields; editor or administrator authorization required.","response":"Updated content object {\"id\":\"integer\",\"title\":\"string\",\"content\":\"string\",\"status\":\"string\",...extra fields}; 404 if not found."},{"method":"PATCH","path":"/wp-json/wp/v2/{kind}/{item_id}","request":"For kind posts, pages, comments, categories, tags, media, widgets, or options; integer item_id; JSON may include title, content, status, and extra fields; editor or administrator authorization required.","response":"Updated content object {\"id\":\"integer\",\"title\":\"string\",\"content\":\"string\",\"status\":\"string\",...extra fields}; 404 if not found."},{"method":"DELETE","path":"/wp-json/wp/v2/{kind}/{item_id}","request":"For kind posts, pages, comments, categories, tags, media, widgets, or options; integer item_id; no body; administrator authorization required.","response":"204 empty body; 404 if not found."}],"stubs":[],"external_dependencies":["Database: SQLAlchemy persistence for users and content, targeting PostgreSQL; test with PostgreSQL or a database test double, not WireMock."]}
```
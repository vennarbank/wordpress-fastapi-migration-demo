## Endpoint parity

Parity: 0 matched, 3 missing, 1 new (legacy total 3)

Legacy routes with no generated counterpart:
- GET /wp-includes/class-wp-widget.php
- GET /wp-includes/widgets/class-wp-widget-text.php
- POST /wp-includes/class-wp-widget.php
Routes new in the generated app:
- GET /health

## Integration contract

## 1. Integration contract

Generated endpoints are:

### Health

| Method | Path | Request | Response |
|---|---|---|---|
| GET | `/health` | No parameters or body | `{"status": "ok"}` |

### Entity endpoints

The same five endpoints are generated for each entity:

`posts`, `pages`, `users`, `comments`, `categories`, `tags`, `media`, `widgets`, and `options`.

| Method | Paths | Request | Response |
|---|---|---|---|
| GET | `/wp-json/wp/v2/{entity}` | No parameters or body | JSON array of objects shaped as `{"id": integer, ...data}` |
| GET | `/wp-json/wp/v2/{entity}/{item_id}` | `item_id`: integer path parameter | JSON object shaped as `{"id": integer, ...data}`; `404 {"detail": "Not found"}` if absent |
| POST | `/wp-json/wp/v2/{entity}` | JSON object body; requires a bearer JWT with role `administrator` or `editor` | Created JSON object shaped as `{"id": integer, ...data}` |
| PUT | `/wp-json/wp/v2/{entity}/{item_id}` | `item_id`: integer path parameter; JSON object body; requires a bearer JWT with role `administrator` or `editor` | Updated JSON object shaped as `{"id": integer, ...data}`; `404 {"detail": "Not found"}` if absent |
| DELETE | `/wp-json/wp/v2/{entity}/{item_id}` | `item_id`: integer path parameter; requires a bearer JWT with role `administrator` or `editor` | `{"deleted": true, "id": integer}`; `404 {"detail": "Not found"}` if absent |

Concrete generated paths are:

- `/wp-json/wp/v2/posts`
- `/wp-json/wp/v2/posts/{item_id}`
- `/wp-json/wp/v2/pages`
- `/wp-json/wp/v2/pages/{item_id}`
- `/wp-json/wp/v2/users`
- `/wp-json/wp/v2/users/{item_id}`
- `/wp-json/wp/v2/comments`
- `/wp-json/wp/v2/comments/{item_id}`
- `/wp-json/wp/v2/categories`
- `/wp-json/wp/v2/categories/{item_id}`
- `/wp-json/wp/v2/tags`
- `/wp-json/wp/v2/tags/{item_id}`
- `/wp-json/wp/v2/media`
- `/wp-json/wp/v2/media/{item_id}`
- `/wp-json/wp/v2/widgets`
- `/wp-json/wp/v2/widgets/{item_id}`
- `/wp-json/wp/v2/options`
- `/wp-json/wp/v2/options/{item_id}`

The generated source does not expose any `/wp-includes/...` endpoints.

## 2. Parity gaps

All three legacy routes marked missing are migration gaps. No analysis or parity-matrix row states that they were deliberately retired:

- `GET /wp-includes/class-wp-widget.php` — migration gap; must be addressed before delivery.
- `GET /wp-includes/widgets/class-wp-widget-text.php` — migration gap; must be addressed before delivery.
- `POST /wp-includes/class-wp-widget.php` — migration gap; must be addressed before delivery.

The generated application only provides the new `GET /health` route. The extracted `WP_Widget_Text` business rules are not represented by any generated endpoint or implementation shown here, including widget registration, visual/legacy mode detection, shortcode handling, gallery guards, filtering, and media max-width injection.

## 3. External dependencies

### Generated application dependencies

- PostgreSQL at `postgresql+psycopg://localhost/wordpress`, accessed through SQLAlchemy and the `psycopg` PostgreSQL driver.
- JWT verification through the `jwt`/PyJWT library. This is an in-process library, not an external service.
- FastAPI/Starlette HTTP runtime. This is application infrastructure, not an external service.

The supplied analysis does not provide a list of kept legacy modules. The generated source calls no legacy PHP module or WordPress service.

### WireMock stubs

No WireMock mappings are applicable. The only external runtime dependency is PostgreSQL, which is a database connection rather than an HTTP service and cannot be represented as a valid WireMock mapping. JWT verification is local and has no network dependency.

## 4. Data migration

A migration is required if the legacy WordPress database contains data that must be preserved.

### Schema

Create the generated tables:

- `posts`
- `pages`
- `users`
- `comments`
- `categories`
- `tags`
- `media`
- `widgets`
- `options`

Each table requires:

- `id BIGINT PRIMARY KEY` with auto-increment/identity behavior.
- `data JSON NOT NULL`, defaulting to `{}`.

### ETL

1. Export legacy records from the WordPress store.
2. Transform each record into the generated table format:
   - Preserve the legacy numeric identifier as `id`.
   - Store the remaining record fields in the `data` JSON column.
3. Preserve widget configuration and option values in `widgets.data` and `options.data`.
4. Load parent records before dependent records where relationships are represented in JSON.
5. Validate row counts, identifier uniqueness, JSON validity, and required non-null fields.
6. Preserve any legacy-to-new identifier mapping needed by references inside JSON.
7. Run application read-after-write checks against each migrated table.

No schema or ETL implementation is present in the supplied generated source.

```integration-envelope
{"endpoints":[{"method":"GET","path":"/health","request":"No parameters or body","response":"{\"status\":\"ok\"}"},{"method":"GET","path":"/wp-json/wp/v2/posts","request":"No parameters or body","response":"JSON array of objects shaped as {\"id\": integer, ...data}"},{"method":"GET","path":"/wp-json/wp/v2/posts/{item_id}","request":"item_id integer path parameter","response":"Object shaped as {\"id\": integer, ...data}"},{"method":"POST","path":"/wp-json/wp/v2/posts","request":"JSON object body; bearer JWT role administrator or editor","response":"Created object shaped as {\"id\": integer, ...data}"},{"method":"PUT","path":"/wp-json/wp/v2/posts/{item_id}","request":"item_id integer path parameter and JSON object body; bearer JWT role administrator or editor","response":"Updated object shaped as {\"id\": integer, ...data}"},{"method":"DELETE","path":"/wp-json/wp/v2/posts/{item_id}","request":"item_id integer path parameter; bearer JWT role administrator or editor","response":"{\"deleted\":true,\"id\":integer}"},{"method":"GET","path":"/wp-json/wp/v2/pages","request":"No parameters or body","response":"JSON array of objects shaped as {\"id\": integer, ...data}"},{"method":"GET","path":"/wp-json/wp/v2/pages/{item_id}","request":"item_id integer path parameter","response":"Object shaped as {\"id\": integer, ...data}"},{"method":"POST","path":"/wp-json/wp/v2/pages","request":"JSON object body; bearer JWT role administrator or editor","response":"Created object shaped as {\"id\": integer, ...data}"},{"method":"PUT","path":"/wp-json/wp/v2/pages/{item_id}","request":"item_id integer path parameter and JSON object body; bearer JWT role administrator or editor","response":"Updated object shaped as {\"id\": integer, ...data}"},{"method":"DELETE","path":"/wp-json/wp/v2/pages/{item_id}","request":"item_id integer path parameter; bearer JWT role administrator or editor","response":"{\"deleted\":true,\"id\":integer}"},{"method":"GET","path":"/wp-json/wp/v2/users","request":"No parameters or body","response":"JSON array of objects shaped as {\"id\": integer, ...data}"},{"method":"GET","path":"/wp-json/wp/v2/users/{item_id}","request":"item_id integer path parameter","response":"Object shaped as {\"id\": integer, ...data}"},{"method":"POST","path":"/wp-json/wp/v2/users","request":"JSON object body; bearer JWT role administrator or editor","response":"Created object shaped as {\"id\": integer, ...data}"},{"method":"PUT","path":"/wp-json/wp/v2/users/{item_id}","request":"item_id integer path parameter and JSON object body; bearer JWT role administrator or editor","response":"Updated object shaped as {\"id\": integer, ...data}"},{"method":"DELETE","path":"/wp-json/wp/v2/users/{item_id}","request":"item_id integer path parameter; bearer JWT role administrator or editor","response":"{\"deleted\":true,\"id\":integer}"},{"method":"GET","path":"/wp-json/wp/v2/comments","request":"No parameters or body","response":"JSON array of objects shaped as {\"id\": integer, ...data}"},{"method":"GET","path":"/wp-json/wp/v2/comments/{item_id}","request":"item_id integer path parameter","response":"Object shaped as {\"id\": integer, ...data}"},{"method":"POST","path":"/wp-json/wp/v2/comments","request":"JSON object body; bearer JWT role administrator or editor","response":"Created object shaped as {\"id\": integer, ...data}"},{"method":"PUT","path":"/wp-json/wp/v2/comments/{item_id}","request":"item_id integer path parameter and JSON object body; bearer JWT role administrator or editor","response":"Updated object shaped as {\"id\": integer, ...data}"},{"method":"DELETE","path":"/wp-json/wp/v2/comments/{item_id}","request":"item_id integer path parameter; bearer JWT role administrator or editor","response":"{\"deleted\":true,\"id\":integer}"},{"method":"GET","path":"/wp-json/wp/v2/categories","request":"No parameters or body","response":"JSON array of objects shaped as {\"id\": integer, ...data}"},{"method":"GET","path":"/wp-json/wp/v2/categories/{item_id}","request":"item_id integer path parameter","response":"Object shaped as {\"id\": integer, ...data}"},{"method":"POST","path":"/wp-json/wp/v2/categories","request":"JSON object body; bearer JWT role administrator or editor","response":"Created object shaped as {\"id\": integer, ...data}"},{"method":"PUT","path":"/wp-json/wp/v2/categories/{item_id}","request":"item_id integer path parameter and JSON object body; bearer JWT role administrator or editor","response":"Updated object shaped as {\"id\": integer, ...data}"},{"method":"DELETE","path":"/wp-json/wp/v2/categories/{item_id}","request":"item_id integer path parameter; bearer JWT role administrator or editor","response":"{\"deleted\":true,\"id\":integer}"},{"method":"GET","path":"/wp-json/wp/v2/tags","request":"No parameters or body","response":"JSON array of objects shaped as {\"id\": integer, ...data}"},{"method":"GET","path":"/wp-json/wp/v2/tags/{item_id}","request":"item_id integer path parameter","response":"Object shaped as {\"id\": integer, ...data}"},{"method":"POST","path":"/wp-json/wp/v2/tags","request":"JSON object body; bearer JWT role administrator or editor","response":"Created object shaped as {\"id\": integer, ...data}"},{"method":"PUT","path":"/wp-json/wp/v2/tags/{item_id}","request":"item_id integer path parameter and JSON object body; bearer JWT role administrator or editor","response":"Updated object shaped as {\"id\": integer, ...data}"},{"method":"DELETE","path":"/wp-json/wp/v2/tags/{item_id}","request":"item_id integer path parameter; bearer JWT role administrator or editor","response":"{\"deleted\":true,\"id\":integer}"},{"method":"GET","path":"/wp-json/wp/v2/media","request":"No parameters or body","response":"JSON array of objects shaped as {\"id\": integer, ...data}"},{"method":"GET","path":"/wp-json/wp/v2/media/{item_id}","request":"item_id integer path parameter","response":"Object shaped as {\"id\": integer, ...data}"},{"method":"POST","path":"/wp-json/wp/v2/media","request":"JSON object body; bearer JWT role administrator or editor","response":"Created object shaped as {\"id\": integer, ...data}"},{"method":"PUT","path":"/wp-json/wp/v2/media/{item_id}","request":"item_id integer path parameter and JSON object body; bearer JWT role administrator or editor","response":"Updated object shaped as {\"id\": integer, ...data}"},{"method":"DELETE","path":"/wp-json/wp/v2/media/{item_id}","request":"item_id integer path parameter; bearer JWT role administrator or editor","response":"{\"deleted\":true,\"id\":integer}"},{"method":"GET","path":"/wp-json/wp/v2/widgets","request":"No parameters or body","response":"JSON array of objects shaped as {\"id\": integer, ...data}"},{"method":"GET","path":"/wp-json/wp/v2/widgets/{item_id}","request":"item_id integer path parameter","response":"Object shaped as {\"id\": integer, ...data}"},{"method":"POST","path":"/wp-json/wp/v2/widgets","request":"JSON object body; bearer JWT role administrator or editor","response":"Created object shaped as {\"id\": integer, ...data}"},{"method":"PUT","path":"/wp-json/wp/v2/widgets/{item_id}","request":"item_id integer path parameter and JSON object body; bearer JWT role administrator or editor","response":"Updated object shaped as {\"id\": integer, ...data}"},{"method":"DELETE","path":"/wp-json/wp/v2/widgets/{item_id}","request":"item_id integer path parameter; bearer JWT role administrator or editor","response":"{\"deleted\":true,\"id\":integer}"},{"method":"GET","path":"/wp-json/wp/v2/options","request":"No parameters or body","response":"JSON array of objects shaped as {\"id\": integer, ...data}"},{"method":"GET","path":"/wp-json/wp/v2/options/{item_id}","request":"item_id integer path parameter","response":"Object shaped as {\"id\": integer, ...data}"},{"method":"POST","path":"/wp-json/wp/v2/options","request":"JSON object body; bearer JWT role administrator or editor","response":"Created object shaped as {\"id\": integer, ...data}"},{"method":"PUT","path":"/wp-json/wp/v2/options/{item_id}","request":"item_id integer path parameter and JSON object body; bearer JWT role administrator or editor","response":"Updated object shaped as {\"id\": integer, ...data}"},{"method":"DELETE","path":"/wp-json/wp/v2/options/{item_id}","request":"item_id integer path parameter; bearer JWT role administrator or editor","response":"{\"deleted\":true,\"id\":integer}"}],"stubs":[],"external_dependencies":["PostgreSQL database at postgresql+psycopg://localhost/wordpress","psycopg PostgreSQL driver","PyJWT library for local HS256 bearer-token verification"]}
```
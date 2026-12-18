## Endpoint parity

Parity: 0 matched, 11 missing, 2 new (legacy total 11)

Legacy routes with no generated counterpart:
- GET /wp-includes/rest-api.php
- GET /wp-includes/rest-api/class-wp-rest-request.php
- GET /wp-includes/rest-api/class-wp-rest-server.php
- GET /wp-includes/rest-api/endpoints/class-wp-rest-attachments-controller.php
- GET /wp-includes/rest-api/endpoints/class-wp-rest-comments-controller.php
- GET /wp-includes/rest-api/endpoints/class-wp-rest-font-faces-controller.php
- GET /wp-includes/rest-api/endpoints/class-wp-rest-widget-types-controller.php
- GET /wp-includes/rest-api/endpoints/class-wp-rest-widgets-controller.php
- POST /wp-includes/rest-api/class-wp-rest-request.php
- POST /wp-includes/rest-api/class-wp-rest-server.php
- POST /wp-includes/rest-api/endpoints/class-wp-rest-widgets-controller.php
Routes new in the generated app:
- GET /health
- GET /wp-json/wp/v2/posts/{param}/autosaves/{param}

## Integration contract

## Integration contract

The source registers these routes. All require a bearer token; the entity routes also require database configuration. Entity requests and responses use the generic `data` object shown in the source, not WordPress-specific schemas.

| Method | Path | Request shape | Response shape |
|---|---|---|---|
| GET, HEAD | `/health` | No body or parameters | `{"status":"ok"}`. The source defines only GET, so HEAD is not registered for this route. |
| GET, HEAD | `/wp-json/wp/v2/{entity_type}` where `entity_type` is `posts`, `pages`, `users`, `comments`, `categories`, `tags`, `media`, `widgets`, `options`, `widget-types`, `abilities`, `application-passwords`, or `attachments` | Query: `page` (default 1, minimum 1), `per_page` (default 50, range 1–100). No body. | GET: array of `{"id": integer, ...data}` objects. Headers: `X-WP-Total`, `X-WP-TotalPages`. HEAD: empty body with pagination headers. |
| POST | `/wp-json/wp/v2/{entity_type}` for the same entity types | JSON `{"data": object}` | HTTP 201; `{"id": integer, ...data}`. |
| GET | `/wp-json/wp/v2/{entity_type}/{item_id}` for the same entity types | Integer path parameter `item_id`; no body. | `{"id": integer, ...data}`; 404 if not found or the entity type does not match. |
| GET, HEAD, POST | `/wp-json/wp/v2/posts/{parent_id}/autosaves` | Integer `parent_id`; POST accepts optional JSON `{"data": object}`. | **Not fully derivable:** the source is truncated inside this handler, before its behavior or response is shown. |

The parity table reports a generated autosave item route, `/wp-json/wp/v2/posts/{param}/autosaves/{param}`, but the provided source ends before showing its registration. Its request and response contract cannot be verified from the source shown, so it is not specified here.

## Parity gaps

The matrix marks all 11 legacy routes as missing. None is identified as deliberately retired in the supplied matrix or analysis; treat each as a migration gap to fix before delivery:

- GET `/wp-includes/rest-api.php`
- GET `/wp-includes/rest-api/class-wp-rest-request.php`
- GET `/wp-includes/rest-api/class-wp-rest-server.php`
- GET `/wp-includes/rest-api/endpoints/class-wp-rest-attachments-controller.php`
- GET `/wp-includes/rest-api/endpoints/class-wp-rest-comments-controller.php`
- GET `/wp-includes/rest-api/endpoints/class-wp-rest-font-faces-controller.php`
- GET `/wp-includes/rest-api/endpoints/class-wp-rest-widget-types-controller.php`
- GET `/wp-includes/rest-api/endpoints/class-wp-rest-widgets-controller.php`
- POST `/wp-includes/rest-api/class-wp-rest-request.php`
- POST `/wp-includes/rest-api/class-wp-rest-server.php`
- POST `/wp-includes/rest-api/endpoints/class-wp-rest-widgets-controller.php`

The extracted legacy rules also describe many WordPress REST behaviors, but the shown generated source does not establish their implementation. In particular, do not treat the generic entity routes as proof that those rules are preserved.

## External dependencies

The supplied context does not identify which legacy modules were kept, so a kept-module inventory cannot be determined from the provided materials. The generated source connects to PostgreSQL through SQLAlchemy, with its URL supplied by deployment configuration. It also uses JWT signing and password-hashing libraries; these are in-process libraries, not external services. No external HTTP service calls are shown, so there are no external-service WireMock stubs to provide. PostgreSQL is not an HTTP dependency and cannot be represented as a meaningful WireMock mapping.

## Data migration

The generated schema defines a `wp_entities` table with an integer ID, an `entity_type`, and JSON `data`. No ETL or legacy schema mapping is present in the supplied source. Before delivery, migrate the required legacy records into that table (or provide a verified mapping to another schema), preserving entity types, IDs where needed, and JSON-compatible fields. No more specific migration steps can be established from the materials provided.

```integration-envelope
{"endpoints":[{"method":"GET","path":"/health","request":"No body or parameters.","response":"JSON object: {\"status\":\"ok\"}."},{"method":"GET, HEAD","path":"/wp-json/wp/v2/{entity_type}","request":"Bearer authorization; query page (default 1, minimum 1) and per_page (default 50, range 1–100). entity_type is one of posts, pages, users, comments, categories, tags, media, widgets, options, widget-types, abilities, application-passwords, attachments.","response":"GET returns an array of objects shaped {\"id\": integer, ...data}, with X-WP-Total and X-WP-TotalPages headers. HEAD returns an empty body with pagination headers."},{"method":"POST","path":"/wp-json/wp/v2/{entity_type}","request":"Bearer authorization; JSON body {\"data\": object}. entity_type is one of posts, pages, users, comments, categories, tags, media, widgets, options, widget-types, abilities, application-passwords, attachments.","response":"HTTP 201; JSON object shaped {\"id\": integer, ...data}."},{"method":"GET","path":"/wp-json/wp/v2/{entity_type}/{item_id}","request":"Bearer authorization; integer item_id path parameter; no body. entity_type is one of posts, pages, users, comments, categories, tags, media, widgets, options, widget-types, abilities, application-passwords, attachments.","response":"JSON object shaped {\"id\": integer, ...data}; 404 when missing or of a different entity type."},{"method":"GET, HEAD, POST","path":"/wp-json/wp/v2/posts/{parent_id}/autosaves","request":"Bearer authorization; integer parent_id; POST accepts optional JSON body {\"data\": object}.","response":"Not fully derivable: the supplied source is truncated inside this handler."}],"stubs":[],"external_dependencies":["PostgreSQL via SQLAlchemy (not HTTP; no WireMock mapping applicable)","JWT signing/verification libraries (in-process; no external service)","Password hashing library (in-process; no external service)"]}
```
## Endpoint parity

Parity: 0 matched, 0 missing, 46 new (legacy total 0)

Routes new in the generated app:
- DELETE /wp-json/wp/v2/categories/{param}
- DELETE /wp-json/wp/v2/comments/{param}
- DELETE /wp-json/wp/v2/media/{param}
- DELETE /wp-json/wp/v2/options/{param}
- DELETE /wp-json/wp/v2/pages/{param}
- DELETE /wp-json/wp/v2/posts/{param}
- DELETE /wp-json/wp/v2/tags/{param}
- DELETE /wp-json/wp/v2/users/{param}
- DELETE /wp-json/wp/v2/widgets/{param}
- GET /health
- GET /wp-json/wp/v2/categories
- GET /wp-json/wp/v2/categories/{param}
- GET /wp-json/wp/v2/comments
- GET /wp-json/wp/v2/comments/{param}
- GET /wp-json/wp/v2/media
- GET /wp-json/wp/v2/media/{param}
- GET /wp-json/wp/v2/options
- GET /wp-json/wp/v2/options/{param}
- GET /wp-json/wp/v2/pages
- GET /wp-json/wp/v2/pages/{param}
- GET /wp-json/wp/v2/posts
- GET /wp-json/wp/v2/posts/{param}
- GET /wp-json/wp/v2/tags
- GET /wp-json/wp/v2/tags/{param}
- GET /wp-json/wp/v2/users
- GET /wp-json/wp/v2/users/{param}
- GET /wp-json/wp/v2/widgets
- GET /wp-json/wp/v2/widgets/{param}
- POST /wp-json/wp/v2/categories
- POST /wp-json/wp/v2/comments
- POST /wp-json/wp/v2/media
- POST /wp-json/wp/v2/options
- POST /wp-json/wp/v2/pages
- POST /wp-json/wp/v2/posts
- POST /wp-json/wp/v2/tags
- POST /wp-json/wp/v2/users
- POST /wp-json/wp/v2/widgets
- PUT /wp-json/wp/v2/categories/{param}
- PUT /wp-json/wp/v2/comments/{param}
- PUT /wp-json/wp/v2/media/{param}

## Integration contract

## Integration contract

All paths below use the literal resource names shown in the generated route decorators. The `{param}` in the parity table corresponds to the handler’s `resource_id` path parameter.

| Method and path | Request shape | Response shape |
|---|---|---|
| GET `/health` | No request body or declared parameters | `{"status": "ok"}` |
| GET `/wp-json/wp/v2/{kind}` for `posts`, `pages`, `users`, `comments`, `categories`, `tags`, `media`, `widgets`, `options` | No request body or declared query parameters | Array of resource `data` objects |
| GET `/wp-json/wp/v2/{kind}/{resource_id}` for those nine kinds | Required path parameter `resource_id` | Resource `data` object; 404 if not found |
| POST `/wp-json/wp/v2/{kind}` for those nine kinds | JSON object with optional `id` (string, integer, or null); extra fields are allowed | 201; resource data object containing the validated string `id` and other submitted fields |
| PUT `/wp-json/wp/v2/{kind}/{resource_id}` for those nine kinds, as shown by the source decorators | Required path parameter `resource_id`; JSON object with optional `id` and extra fields allowed | Resource data object containing the path ID and submitted fields other than the body’s `id`; 404 if not found |
| DELETE `/wp-json/wp/v2/{kind}/{param}` for the nine kinds listed in the parity table | The parity table lists the route; the provided source excerpt ends before the DELETE handler | **Cannot determine from the supplied source excerpt.** |

Resource creation and replacement require a bearer token with an editor, author, or administrator role. The shown source defines no authentication requirement for GET routes. Error responses include 401/403 for authorization failures, 422 for invalid IDs, and 409 for duplicate creation.

The parity table lists 46 new routes and no legacy routes. Its PUT list is truncated after `/media/{param}`; the generated source excerpt shows PUT decorators for all nine resource kinds. DELETE response and request details are not present in the excerpt, so they cannot be specified without guessing.

## Parity gaps

There are no legacy routes marked missing: the parity table reports a legacy total of zero. All 46 listed routes are classified as new, not as missing legacy routes. The supplied source excerpt does not include the DELETE handler body, so its behavior remains unverified.

## External dependencies

- Kept legacy modules: `wp-includes/blocks/legacy-widget.php`, `loginout.php`, `post-template.php`, `query-no-results.php`, `query-pagination-next.php`, `query-pagination-numbers.php`, `query-pagination-previous.php`, and `query-total.php`. The shown generated code does not call these modules.
- Third-party services: none shown as called by the generated code. PostgreSQL is the target database, not an external service to stub.
- WireMock stubs: none needed based on the supplied code.

## Data migration

The target model stores resources in PostgreSQL table `wp_resources`, with an auto-increment integer primary key, `kind`, `resource_id`, and JSONB `data`; `(kind, resource_id)` is unique. Migration requires mapping any legacy resource records into those columns, preserving their resource family and ID, and placing the resource representation in `data`. The supplied context does not identify a legacy database schema or records, so exact extraction and field-mapping steps cannot be specified. The shown `wp_users` table is separate; no migration mapping for it is provided.

```integration-envelope
{"endpoints":[{"method":"GET","path":"/health","request":"No body or declared parameters","response":"{\"status\":\"ok\"}"},{"method":"GET","path":"/wp-json/wp/v2/{kind}","request":"No body or declared query parameters; kind is one of posts, pages, users, comments, categories, tags, media, widgets, options","response":"Array of resource data objects"},{"method":"GET","path":"/wp-json/wp/v2/{kind}/{resource_id}","request":"Required resource_id path parameter; kind is one of posts, pages, users, comments, categories, tags, media, widgets, options","response":"Resource data object; 404 if not found"},{"method":"POST","path":"/wp-json/wp/v2/{kind}","request":"JSON object with optional id (string, integer, or null); extra fields allowed; kind is one of posts, pages, users, comments, categories, tags, media, widgets, options","response":"201; resource data object containing validated string id and submitted fields"},{"method":"PUT","path":"/wp-json/wp/v2/{kind}/{resource_id}","request":"Required resource_id path parameter and JSON object with optional id and extra fields allowed; kind is one of posts, pages, users, comments, categories, tags, media, widgets, options","response":"Resource data object containing path id and submitted fields except body id; 404 if not found"},{"method":"DELETE","path":"/wp-json/wp/v2/{kind}/{param}","request":"Route listed in parity table for posts, pages, users, comments, categories, tags, media, widgets, options; handler source not supplied","response":"Not determinable from supplied source"}],"stubs":[],"external_dependencies":[]}
```
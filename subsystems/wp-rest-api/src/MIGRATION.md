# Migration Runbook (generated)

Source: /app/workspace/workspace_job-273bdebd/wp_rest_api

Target stack: Python 3.11 + FastAPI + PostgreSQL

## Endpoint parity (deterministic scan)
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

## Open questions from the PRD (resolve before cutover)
- What authentication mechanism replaces the legacy authentication layer?
- What does the blank Auth target represent, and which identity and capability provider should FastAPI use?
- What are the exact paths, methods, namespaces, and parameter schemas for the eight route handlers?
- Which legacy data source supplies the implied persistent entities?
- Does PostgreSQL become the system of record for all implied entities?
- What are the legacy identifiers, uniqueness rules, foreign keys, and retention rules?
- Which registered runtime objects and integrations must exist in the target environment?
- What compatibility-test fixtures and expected payloads are required?
- Should remote plugin-directory and media operations be synchronous, queued, or disabled?
- What are the deployment and PostgreSQL infrastructure requirements?
- Which clients depend on exact headers, links, contexts, or error payloads?
- What privacy, retention, and deletion requirements apply to passwords, emails, comments, and attachment metadata?
- What observability and audit events are required?
- What are the exact paths, methods, and parameter schemas for each of the eight legacy handlers, and how do they map to the target routes?
- What are the existing source-of-truth systems, identifiers, keys, and retention rules for legacy data that must be migrated into PostgreSQL?
- Which registered post types, sidebars, widgets, abilities, image sizes, blocks, patterns, and plugin-directory integrations must be present in the target environment?
- What deployment, hosting, PostgreSQL version, and connection-pooling requirements apply?
- What privacy, retention, and deletion requirements apply to emails, comments, and attachment metadata?
- What are the exact paths, methods, namespaces, and parameter schemas for each of the eight legacy handlers?
- Which registered post types, sidebars, widgets, abilities, image sizes, blocks, patterns, and plugin-directory integrations will be available in the target runtime?

## Business rules to verify post-cutover
# REST API Business Rules

## Widgets

### Access and reads
- Widget collection and individual-widget reads allow access when the requested sidebar, or any sidebar in the collection, has `show_in_rest` enabled; otherwise they fall back to the controller’s general permission check. [wp-includes/rest-api/endpoints/class-wp-rest-widgets-controller.php:115-128] [wp-includes/rest-api/endpoints/class-wp-rest-widgets-controller.php:178-189] [wp-includes/rest-api/endpoints/class-wp-rest-widgets-controller.php:199-203]
- Collection reads can filter by sidebar and omit inaccessible sidebars when the general permission check fails; `HEAD` returns an empty response body. [wp-includes/rest-api/endpoints/class-wp-rest-widgets-controller.php:138-168]
- Reading a widget returns a 404 if it has no sidebar. [wp-includes/rest-api/endpoints/class-wp-rest-widgets-controller.php:213-227]

### Create, update, and delete
- Creating a widget saves it before assigning it to the requested sidebar; save errors stop processing, and a successful response uses edit context and status 201. [wp-includes/rest-api/endpoints/class-wp-rest-widgets-controller.php:250-272]
- Updating first refreshes sidebar/widget state. If the widget is not in a sidebar and corresponds to a registered `WP_Widget`, the request returns 404; a non-`WP_Widget` may proceed without a sidebar. [wp-includes/rest-api/endpoints/class-wp-rest-widgets-controller.php:296-324]
- Updating saves widget data only when `instance` or `form_data` is present; save errors stop processing. If a `sidebar` parameter is supplied and differs from the current sidebar, the widget is reassigned. The response uses edit context. [wp-includes/rest-api/endpoints/class-wp-rest-widgets-controller.php:326-345]
- Deleting a widget requires it to belong to a sidebar; otherwise the response is 404. The deletion flow sets edit context and branches on `force`; when true, it prepares a response and sets up deletion form data before firing the `delete_widget` action. [wp-includes/rest-api/endpoints/class-wp-rest-widgets-controller.php:371-418]

## Abilities

### Categories
- Category slugs must match lowercase alphanumeric segments separated by single hyphens. [wp-includes/rest-api/endpoints/class-wp-rest-abilities-v1-categories-controller.php:59-69]
- Category collection and individual reads require the `read` capability. [wp-includes/rest-api/endpoints/class-wp-rest-abilities-v1-categories-controller.php:172-175] [wp-includes/rest-api/endpoints/class-wp-rest-abilities-v1-categories-controller.php:184-186]
- Collection parameters default to page 1 and 50 items per page; page minimum is 1, and per-page range is 1–100. [wp-includes/rest-api/endpoints/class-wp-rest-abilities-v1-categories-controller.php:281-297]
- Collection pagination uses the requested page and per-page size; pages beyond the last return no items. The response includes total and total-page headers, a previous link when page exceeds 1, and a next link when page is below the maximum. A `HEAD` request returns an empty body while retaining pagination headers and applicable links. [wp-includes/rest-api/endpoints/class-wp-rest-abilities-v1-categories-controller.php:88-113] [wp-includes/rest-api/endpoints/class-wp-rest-abilities-v1-categories-controller.php:121-139]
- A missing category returns a 404. [wp-includes/rest-api/endpoints/class-wp-rest-abilities-v1-categories-controller.php:150-158]

### Ability listing
- Ability names must contain only letters, digits, hyphens, or slashes. [wp-includes/rest-api/endpoints/class-wp-rest-abilities-v1-list-controller.php:59-69]
- Collection queries always require `show_in_rest` metadata to be true; caller-supplied metadata is merged first so it cannot override that requirement. Optional non-empty category, namespace, and required-capabilities filters are applied. [wp-includes/rest-api/endpoints/class-wp-rest-abilities-v1-list-controller.php:88-110]
- Ability collection reads require the `read` capability. [wp-includes/rest-api/endpoints/class-wp-rest-abilities-v1-list-controller.php:190-204]
- Collection pagination uses the requested page and per-page size; pages beyond the last return no items. The response includes total and total-page headers, a previous link when page exceeds 1, and a next link when page is below the maximum. A `HEAD` request returns an empty body while retaining pagination headers and applicable links. [wp-includes/rest-api/endpoints/class-wp-rest-abilities-v1-list-controller.php:112-157]
- An ability that does not exist or is not marked `show_in_rest` returns a 404. [wp-includes/rest-api/endpoints/class-wp-rest-abilities-v1-list-controller.php:168-179]

### Ability execution
- Ability names must match letters, digits, hyphens, and slashes; execution returns 404 if the ability does not exist. [wp-includes/rest-api/endpoints/class-wp-rest-abilities-v1-run-controller.php:45-55] [wp-includes/rest-api/endpoints/class-wp-rest-abilities-v1-run-controller.php:89-97]
- Read-only abilities require GET; abilities marked both destructive and idempotent accept PUT or DELETE; all others require POST. Invalid methods return 405. [wp-includes/rest-api/endpoints/class-wp-rest-abilities-v1-run-controller.php:127-155]
- An ability must exist and have `show_in_rest` enabled to pass the REST permission check. [wp-includes/rest-api/endpoints/class-wp-rest-abilities-v1-run-controller.php:167-175]
- POST and PUT reject `input` in the query string; DELETE rejects `input` in JSON or form body. Input is read from the query for GET and DELETE, and from JSON, then form body, for other methods. [wp-includes/rest-api/endpoints/class-wp-rest-abilities-v1-run-controller.php:185-210] [wp-includes/rest-api/endpoints/class-wp-rest-abilities-v1-run-controller.php:260-271]
- The ability prepares input before its permission check; preparation errors default to HTTP 400 only when no status is set. Permission errors receive the authorization-required status; a false permission result also returns that status. [wp-includes/rest-api/endpoints/class-wp-rest-abilities-v1-run-controller.php:212-230] [wp-includes/rest-api/endpoints/class-wp-rest-abilities-v1-run-controller.php:242-249]
- Execution propagates ability errors; successful results are prepared using the ability’s output schema before being returned, preserving empty objects for JSON encoding. [wp-includes/rest-api/endpoints/class-wp-rest-abilities-v1-run-controller.php:99-112]

## Application Passwords

- Listing, reading, creating, editing, and deleting application passwords require `list_app_passwords`, `read_app_password`, `create_app_password`, `edit_app_password`, and `delete_app_passwords`, respectively. Each check first resolves the target user and propagates resolution errors. [wp-includes/rest-api/endpoints/class-wp-rest-application-passwords-controller.php:112-128] [wp-includes/rest-api/endpoints/class-wp-rest-application-passwords-controller.php:165-181] [wp-includes/rest-api/endpoints/class-wp-rest-application-passwords-controller.php:209-225] [wp-includes/rest-api/endpoints/class-wp-rest-application-passwords-controller.php:292-308] [wp-includes/rest-api/endpoints/class-wp-rest-application-passwords-controller.php:366-382]
- Creating prepares request data before storing it; on success, the response includes the newly generated, chunked password, uses edit context, returns HTTP 201, and includes a `Location` header. [wp-includes/rest-api/endpoints/class-wp-rest-application-passwords-controller.php:235-281]
- Updating resolves the existing password and prepares request data before saving; errors from those steps or the save are propagated. On success it fires the post-insert action with `creating` false and returns the item in edit context. [wp-includes/rest-api/endpoints/class-wp-rest-application-passwords-controller.php:318-356]
- Deleting all passwords for a user propagates deletion errors; success returns `deleted: true` and the deletion count. [wp-includes/rest-api/endpoints/class-wp-rest-a

## Integration contract
5 endpoint(s) documented, 0 WireMock stub(s) shipped under wiremock/mappings/, 3 external dependenc(ies). Full contract (including the data-migration section): docs/integration_contract.md in the job artifacts.

## Verification status
See bom.json (conformance gates, scans, approvals) next to this tree.

# PRD: WordPress Legacy Migration (PHP/JavaScript to Python 3.11 + FastAPI + PostgreSQL)

## Overview

Build a clean Python 3.11 + FastAPI REST API service backed exclusively by PostgreSQL, implementing the core WordPress domain entities—posts, pages, users, comments, categories, tags, media, widgets, and options—with `/wp-json/wp/v2/*`-compatible routes and a `/health` endpoint.

- **Source:** 1,945 PHP files and 464 JavaScript files detected; 4,847 files walked and 600 code files parsed. The scan was truncated by caps. It detected 81 file-routed PHP route handlers and MySQL calls. Build tools: npm/yarn. Dependencies: 0 detected.
- **Target stack:** Python 3.11 + FastAPI + PostgreSQL. Replace legacy WordPress cookie/nonce authentication with JWT Bearer authentication and role-based access control, using PyJWT/passlib.
- **Database:** The source scan detected MySQL calls and the matrix says “Keep schema, upgrade driver.” The target design and HITL decision require PostgreSQL exclusively, replacing MySQL/wpdb with SQLAlchemy and psycopg or asyncpg.
- **Operator scope:** Keep public API signatures stable and use parameterised queries only.
- **Covered:** The business-rule dossier for the Widgets REST controller, Customizer header image models, PHP AI Client API-based provider classes, Abilities REST API, Application passwords REST controller, Attachments REST controller, Autosaves REST controller, and Block directory controller.
- **Scope boundary:** Specify the rules visible in the dossier. Where source truncation leaves behaviour unknown, do not infer it. The route count is a lexical scan result, not verification of every dynamic route.

### Matrix decisions

| Area | Item | Decision | Treatment |
|---|---|---|---|
| Tech Stack | PHP (1945), JavaScript (464) | Replace | Replace with Python 3.11 + FastAPI + PostgreSQL. Build-tool note: npm/yarn. |
| Database | MySQL | Keep (source classification); target clarified | The source uses MySQL and the matrix says “Keep schema, upgrade driver”; the target design and HITL decision require PostgreSQL exclusively, replacing MySQL/wpdb with SQLAlchemy and psycopg or asyncpg. |
| Dependencies | 0 detected | Review | No dependencies were detected in the scan. |
| API Endpoints | 81 route handlers | Port | Port detected handlers to target-framework routing. |
| Endpoints (PHP (file-routed)) | 81 route handlers | Port | Port detected handlers to target-framework routing; confirm dynamic routes by hand because detection was lexical. |
| Authentication | See source | Replace | Replace legacy WordPress cookie/nonce authentication with JWT Bearer authentication and role-based access control, using PyJWT/passlib. |
| Files | 4,847 files | Informational | 600 code files were parsed; the scan was truncated by caps. |

## Functional Requirements

Every endpoint preserves its legacy route, parameters, status codes, and error codes where specified below.

### FR-1 Core API and authentication

- **FR-1.1:** Provide a REST API service with `/wp-json/wp/v2/*`-compatible routes for posts, pages, users, comments, categories, tags, media, widgets, and options, plus `/health`.
- **FR-1.2:** Authenticate with JWT Bearer tokens and enforce role-based access control. This replaces legacy WordPress cookie/nonce authentication.
- **FR-1.3:** Use PostgreSQL exclusively, with SQLAlchemy and psycopg or asyncpg.
- **FR-1.4:** Port detected route handlers to FastAPI routing while preserving public API signatures. Do not infer unverified handler details from the route-count scan.

### FR-2 Widgets (`wp/v2/widgets`)

- **FR-2.1:** Mount at `wp/v2/widgets`. Batching is allowed for `v1` only. Item IDs match `[\w\-]+`. Item GET `context` defaults to `view`. DELETE takes an optional boolean `force`.
- **FR-2.2:** List permission is granted if any of these holds, in order: the requested `sidebar` has `show_in_rest`; any registered sidebar has `show_in_rest`; or the generic `permissions_check` passes.
- **FR-2.3:** Single-item read is allowed if the widget’s sidebar has `show_in_rest`; otherwise `permissions_check` must pass. A sidebar is publicly readable only if its `show_in_rest` is non-empty. Create, update, and delete delegate to `permissions_check`.
- **FR-2.4:** `get_items`:
  - A HEAD request returns an empty response immediately.
  - The `sidebar` filter is a strict match.
  - If `permissions_check` fails, only `show_in_rest` sidebars are listed.
  - Widgets whose response preparation errors are silently skipped.
- **FR-2.5:** `get_item` returns 404 `rest_widget_not_found` if the widget is in no sidebar.
- **FR-2.6:** `create_item` saves the widget into the requested `sidebar`, returns the save error if there is one, assigns the widget to that sidebar, forces `context=edit`, and responds 201.
- **FR-2.7:** `update_item`:
  - First runs the batch workaround (`wp_get_sidebars_widgets()`, then `retrieve_widgets()`, trac #53657) so widgets are not wrongly moved to `wp_inactive_widgets`.
  - Returns 404 only if there is no sidebar and the widget is a registered `WP_Widget` object. Non-`WP_Widget` widgets may have no sidebar.
  - Saves only if `instance` or `form_data` is present, and returns the save error if there is one.
  - Reassigns the sidebar only if the `sidebar` parameter is present and differs from the current one.
  - Forces `context=edit`.
- **FR-2.8:** `delete_item` applies the same batch workaround, returns 404 `rest_widget_not_found` if the widget is in no sidebar, and forces `context=edit`. With `force`, it builds the response before deletion, parses the ID into `id_base`, overwrites `$_POST` and `$_REQUEST` with a simulated delete payload, fires the `delete_widget` action, and calls the registered widget update callback. The non-force path is not visible in the provided source.

### FR-3 Customizer header image models

- **FR-3.1:** `ImageModel` defaults to `attachment_id=0`, empty `url` and `thumbnail`, timestamp now, empty `choice`, `selected=false`, and `random=false`.
- **FR-3.2:** `hide` clears `choice` and sets `header_image` and `header_image_data` to `'remove-header'`.
- **FR-3.3:** `destroy` triggers `hide` on the current header first if this image is the current one (current ID is truthy and equal). It posts `custom-header-remove` with the remove nonce, `wp_customize=on`, the theme stylesheet, and the attachment ID, then triggers `destroy` on the model.
- **FR-3.4:** `save`:
  - A random choice sets both settings to `header.random`.
  - A default image (has `defaultName`) sets `header_image` to the URL and `header_image_data` to `defaultName`.
  - An uploaded image sets `header_image` to the URL and `header_image_data` to the whole header object.
  - It then triggers `control:setImage` on the combined list.
- **FR-3.5:** `importImage` does nothing if `attachment_id` is undefined; otherwise it posts `custom-header-add` with the add nonce.
- **FR-3.6:** `shouldBeCropped` returns false if any of these holds: both dimensions are flexible; width is flexible and the theme height equals the image height; height is flexible and the theme width equals the image width; or the theme dimensions exactly equal the image dimensions. Otherwise, it returns false when the image width is `<=` the theme width and true when it is greater.
- **FR-3.7:** `ChoiceList` is ordered newest timestamp first. Its `initialize`:
  - Type defaults to `uploaded` and data defaults to the uploaded headers.
  - The current choice has its HTTP(S) protocol stripped.
  - If the current header is a random choice, the current value becomes the raw `header_image` setting.
  - Items without `attachment_id` get `defaultName` set to their index.
  - A missing timestamp becomes 0.
  - `choice` is the URL’s filename.
  - An item is `selected` if its protocol-stripped URL equals the current choice.
  - Items are added silently, and the random choice is added only if the list is non-empty.
- **FR-3.8:** A random choice matches `^random-(uploaded|default)-image$`. On add, `maybeRemoveOldCrop` removes an older model with the same non-empty `attachment_id`. `maybeAddRandomChoice` adds the random choice when the collection size is exactly 1. The random choice is named `random-<type>-image`, with timestamp 0 and size 245×41, and is selected if `initialChoice` matches the type.
- **FR-3.9:** The list title is hidden when there are fewer than 2 items. `setImage` deselects all and selects the given model. `removeImage` deselects all. `DefaultsList` sets type `default` and the theme’s default header data, then runs the parent initialize.

### FR-4 AI Client provider classes

- **FR-4.1:** `AbstractApiBasedModel` defaults to an empty `ModelConfig` and null request options. `prepareFunctionParametersForRequest` returns the declaration’s parameters unchanged by default, may be overridden, and must be called by providers when building tool payloads. The public accessors are `final`. `ApiBasedModelInterface` declares only `setRequestOptions` and nullable `getRequestOptions`.
- **FR-4.2:** Metadata directory lookups:
  - Explicit metadata wins over the provider list for `getModelMetadata` and `hasModelMetadata`.
  - A missing ID raises `InvalidArgumentException` with message `No model with ID %s was found in the provider`.
  - `listModelMetadata` merges explicit entries over the listed ones by ID and returns a reindexed list.
  - Explicit lookups are memoized per request. Misses are cached as null, only unchecked IDs trigger `createModelMetadataForExplicitModelIds`, and null entries are filtered from results.
  - By default there is no explicit metadata. Providers may override this to avoid a live list request.
- **FR-4.3:** The provider model list is cached for 86,400 seconds under the key `ai_client_<AiClient::VERSION>_<md5(class)>`, so the cache is per provider class and per library version.
- **FR-4.4:** A provider is configured if listing its model metadata succeeds. Any `Exception` returns false instead of propagating.

### FR-5 Abilities REST API (`wp-abilities/v1`)

- **FR-5.1 Pagination:** For categories and abilities lists, load all items and then slice in memory. `total` is the count of all items and `max_pages = (int) ceil(total / per_page)`. HEAD returns an empty body but still sends pagination headers. If `page > max_pages`, return an empty list. Always send `X-WP-Total` and `X-WP-TotalPages` as strings. The link base is the collection URL plus URL-encoded original query parameters. Send `prev` only when `page > 1`, clamping its target to `max(1, max_pages)` when needed; send `next` only when `page < max_pages`. In the abilities list, `page` defaults to 1 and has minimum 1.
- **FR-5.2 Categories:** Provide read-only collection and item routes. `slug` matches `^[a-z0-9]+(?:-[a-z0-9]+)*$`. Collection parameters are `page` (integer, default 1, minimum 1), `per_page` (integer, default 50, minimum 1, maximum 100), and `context` (default `view`). Both routes require `current_user_can('read')`, without a per-category check. Missing categories return 404 `rest_ability_category_not_found`. Return `slug`, `label`, `description`, `meta`, and registered additional fields filtered by context. Add `self`, `collection`, and `abilities` links (the abilities list filtered by `category=<slug>`) only when `_links` or `_embedded` is requested. Properties are read-only; `slug` and `label` appear in view, edit, and embed; `description` and `meta` appear in view and edit only.
- **FR-5.3 Abilities list:** Provide read-only collection and item routes. `name` matches `^[a-zA-Z0-9\-\/]+$`. Both routes require `current_user_can('read')`; per-ability capabilities are checked only on run. Always force `meta.show_in_rest = true`, including over caller-supplied `meta`; apply non-empty `category` and `namespace` filters; a truthy `has_required_capabilities` sets that query flag to true. Missing abilities and abilities with falsy `show_in_rest` both return 404 `rest_ability_not_found`. Return `name`, `label`, `description`, `category`, `required_capabilities`, `input_schema`, `output_schema`, and `meta`, with schemas passed through `wp_prepare_json_schema_for_client` and results filtered by context (default `view`). Add `self`, `collection`, and `wp:action-run` links only when `_links` or `_embedded` is requested. Properties are read-only: `description`, `required_capabilities`, `input_schema`, `output_schema`, and `meta` appear in view and edit only; `name`, `label`, and `category` also appear in embed. `meta.annotations` has nullable booleans `readonly`, `destructive`, `idempotent`, and `open_world`, and allows additional properties; `meta.public` is boolean.
- **FR-5.4 Ability run route:** Route `abilities/{name}/run` accepts names matching the non-greedy pattern `[a-zA-Z0-9\-\/]+`, including slashes. Register all HTTP methods and enforce method restrictions at request time. `data_processing` is false; return the result (object, array, or scalar) as returned, unaffected by `_fields`, `_embed`, or links. `input` accepts integer, number, boolean, string, array, object, or null; default null; sanitisation is disabled.
- **FR-5.5 Ability run methods and permissions:** Default allowed method is POST. A truthy `readonly` annotation means GET only and takes precedence. When both `destructive` and `idempotent` are truthy, allow PUT or DELETE. Otherwise return 405 `rest_ability_invalid_method` with the message appropriate to the applicable method rule. Permission checks, in order:
  1. Return 404 `rest_ability_not_found` for a missing ability or falsy `show_in_rest`.
  2. Reject disallowed methods.
  3. Reject POST or PUT when `input` is in the query string with 400 `rest_ability_invalid_input_location`.
  4. Reject DELETE when `input` is in JSON or form body with the same 400.
  5. Prepare input and add status 400 to a `WP_Error` only if it has no status.
  6. Check permissions on prepared input. A permission `WP_Error` receives `rest_authorization_required_code()`; a falsy result returns `rest_ability_cannot_execute` with that status (401 logged out, 403 logged in).
- **FR-5.6 Ability execution:** Return 404 `rest_ability_not_found` if the ability is missing; execution relies on the permission callback for `show_in_rest`. Return an execution `WP_Error` unchanged. Prepare successful output against the output schema using `wp_prepare_json_value_for_client`, preserving empty objects, including nested ones. GET and DELETE take `input` from the query string; POST and PUT take it from JSON body first, then form body; default null. The execution schema is an object with one read-only `result` property of any JSON type in view and edit. `sanitize_input_for_ability` is deprecated since 7.2.0, triggers a deprecation notice, returns input unchanged, and is not registered as a sanitizer.

### FR-6 Application passwords

- **FR-6.1:** Routes are nested under a user; `user_id` is digits or `me`, and item `uuid` matches word characters or `-`. `/introspect` returns the current item, with `context` defaulting to `view`. Create arguments derive from the item schema, and update arguments derive from the EDITABLE variant.
- **FR-6.2:** Every permission check first resolves the target user and returns resolution errors unchanged. Use per-action capabilities against that user’s ID. Denials use `rest_authorization_required_code()` and these mappings: list `list_app_passwords` → `rest_cannot_list_application_passwords`; read `read_app_password` plus the UUID → `rest_cannot_read_application_password`; create `create_app_password` → `rest_cannot_create_application_passwords`; edit `edit_app_password` plus the UUID → `rest_cannot_edit_application_password`; delete all `delete_app_passwords` → `rest_cannot_delete_application_passwords`.
- **FR-6.3:** Create, returning early on errors: resolve user; prepare item; create password with slashed data; re-read by new UUID; add chunked plaintext `new_password` (the only place plaintext is exposed); update additional fields; fire `rest_after_insert_application_password` with `creating=true`; force `context=edit`; return 201 with `Location` set to the self link.
- **FR-6.4:** Update: resolve user; fetch existing password and propagate missing-item errors; prepare item; update by UUID with slashed data; update additional fields; re-read item; fire `rest_after_insert_application_password` with `creating=false`; force `context=edit`. List returns every password for the user, prepared. Delete-all returns `{deleted: true, count: N}` and propagates deletion errors.

### FR-7 Attachments

- **FR-7.1:** Batching is disabled. `post-process` accepts POST with required `action` restricted to `create-image-subsizes`. The `edit` route is guarded by `edit_media_item_permissions_check`. `sideload` and `finalize` routes exist only when `wp_is_client_side_media_processing_enabled()` is true; finalize uses the same permission check as edit.
- **FR-7.2 Sideload:** `image_size` is required and is either a string or an array of at least one non-empty string. Validate schema first, then each name against sizes registered at request time. `convert_format` is boolean, default true. Record each created filename in post meta `_wp_sideloaded_file`, one row per value. The source-format original uses size token `source_original` and meta key `source_image`. The finalize check is intended to confirm that stored sub-sizes were produced by sideload, preventing client-supplied names from pointing to another attachment’s files; its implementation is not visible in the provided source.
- **FR-7.3 Finalize:** `sub_sizes` is an array defaulting to empty, with at most 100 entries. Validate schema first, then each entry’s `image_size` against sizes registered at request time; report errors as `param[index][image_size]`. Require `image_size`; `width`, `height`, and `filesize` are integers ≥ 1; `mime_type` matches `^image/.*`; `file` and `original_image` are non-empty strings.
- **FR-7.4 Create:** Extend parent create arguments only for CREATABLE requests. Add `generate_sub_sizes` and `convert_format` booleans, both default true. Add `url` as a URI-format string sanitized with `sanitize_url` for external-image sideloading. After schema validation, require `wp_http_validate_url()` to pass; otherwise return 400 `rest_invalid_url`. This blocks non-HTTP(S) schemes and private or local hosts.

### FR-8 Autosaves

- **FR-8.1:** Fall back to default posts and revisions controllers when the post type defines none. Namespace defaults to `wp/v2`; `parent_base` falls back to the post type when `rest_base` is empty. Routes are `/{parent_base}/{id}/autosaves` (GET, POST) and `/{parent_base}/autosaves/{id}` (GET). Single GET uses the revisions controller’s `get_item_permissions_check`. Create arguments are the parent controller’s EDITABLE arguments. Extend the revision schema with read-only `preview_link` (URI, edit context).
- **FR-8.2:** Listing requires a valid parent and `edit_post`; otherwise it returns `rest_cannot_read` with `rest_authorization_required_code()`. Create with an empty `id` returns 404 `rest_post_invalid_id`; otherwise delegate to the parent controller’s `update_item_permissions_check`.
- **FR-8.3:** Create marks the request as autosave by defining `DOING_AUTOSAVE`, unless `WP_RUN_CORE_TESTS` or `DOING_AUTOSAVE` is already defined. Load the parent post and propagate errors; build post data through the parent controller; check `wp_check_post_lock`. A draft is status `draft` or `auto-draft`. Update the parent directly, without a revision, only when it is a draft, authored by the current user, and has no active lock. Otherwise create a per-user autosave revision, casting request `meta` to an array. Return the autosave with `context=edit`; propagate errors from either path.
- **FR-8.4:** Create an autosave revision only when it differs from the saved post. Compare whitespace-normalised shared revision fields. Meta differs if any revisioned key’s new value (missing treated as `''`) is strictly unequal to its raw stored value. Maintain one autosave per author and overwrite an existing one.
- **FR-8.5:** Single GET returns 404 `rest_post_invalid_id` if parent ≤ 0 and 404 `rest_post_no_autosave` if none exists. Collection GET returns empty early for HEAD and includes only revisions whose `post_name` contains `{parent_id}-autosave`, fetched with `check_enabled=false`.

### FR-9 Block directory

- **FR-9.1:** Provide `GET wp/v2/block-directory/search`, taking arguments from collection parameters. Require both `install_plugins` and `activate_plugins`; otherwise return `rest_block_directory_cannot_view` with `rest_authorization_required_code()`. Handler behavior and response shape beyond these details are not specified by the available source.

## Non-Functional Requirements

- **Compatibility:** Preserve the routes, request behaviour, status codes, error codes, headers, and response shapes specified in the Functional Requirements while exposing the target `/wp-json/wp/v2/*`-compatible API.
- **Security:**
  - Use parameterised queries only.
  - Enforce JWT Bearer authentication and role-based access control.
  - Retain the attachment external-URL restrictions: validate with `wp_http_validate_url()` after schema validation, blocking non-HTTP(S) schemes and private or local hosts.
  - Expose plaintext application passwords only in the create response.
  - Do not reveal hidden abilities through list or item lookup.
- **Database:** PostgreSQL is the sole database. Use SQLAlchemy with psycopg or asyncpg.
- **Data hygiene:** The ingest scan scanned 4,000 files and reported PII findings of card=6 and email=123, plus 7 credential-shaped strings. These are reported, not blocking requirements. Do not reproduce detected sensitive values in generated output.
- **Performance:** Preserve the 86,400-second provider model-list cache and per-request explicit metadata memoization.
- **Coverage:** The source scan walked 4,847 files and parsed 600 code files; it was truncated by caps. Implement only verified behaviour for dossier-covered handlers. Do not infer behaviour omitted from the dossier.

## Data Model

The target design explicitly includes posts, pages, users, comments, categories, tags, media, widgets, and options. The dossier additionally names application passwords, sidebars, abilities and ability categories, autosaves, attachments, and sub-sizes. Detailed fields and relationships are unspecified except where stated.

```mermaid
erDiagram
    USER ||--o{ APPLICATION_PASSWORD : owns
    USER ||--o{ AUTOSAVE : authors
    SIDEBAR ||--o{ WIDGET : contains
    ABILITY_CATEGORY ||--o{ ABILITY : categorises
    POST ||--o{ AUTOSAVE : has
    ATTACHMENT ||--o{ SUB_SIZE : has

    APPLICATION_PASSWORD {
        string uuid
    }
    ABILITY_CATEGORY {
        string slug
        string label
        string description
        json meta
    }
    ABILITY {
        string name
        string label
        string description
        string category
        json input_schema
        json output_schema
        json meta
    }
    SUB_SIZE {
        string image_size
        int width
        int height
        int filesize
        string mime_type
        string file
        string original_image
    }
```

## Migration Constraints

- Replace **“PHP (1945), JavaScript (464)”** with Python 3.11 + FastAPI + PostgreSQL.
- Use PostgreSQL exclusively, replacing MySQL/wpdb with SQLAlchemy and psycopg or asyncpg, as required by the clarified target design.
- Replace legacy WordPress cookie/nonce authentication with JWT Bearer authentication and role-based access control, using PyJWT/passlib.
- Port the 81 detected file-routed PHP handlers to target-framework routing. The route detection was lexical, so confirm dynamic routes against source.
- Keep public API signatures stable and use parameterised queries only.
- The source scan walked 4,847 files but parsed 600 code files and was truncated by caps. The business-rule dossier also identifies truncated source sections; do not assume omitted handler behaviour.

## Open Questions

1. What exact PostgreSQL schema, columns, indexes, and relationships are required beyond the fields and entities specified here? **Blocking:** No. **Needs:** Product and database owners.
2. What are the behaviours of the widget `permissions_check`, `save_widget`, `retrieve_widgets`, and `prepare_item_for_response` methods, and the non-force delete path? **Blocking:** No. **Needs:** Legacy source owner.
3. What are the abilities list controller’s collection-parameter definitions beyond those visible in the dossier? **Blocking:** No. **Needs:** Legacy source owner.
4. What are the application-password single-item delete, preparation, and schema behaviours? **Blocking:** No. **Needs:** Legacy source owner.
5. What are the attachment create, sideload, finalize, edit, and post-process handler and permission behaviours omitted from the truncated source, including the implementation of the finalize check against `_wp_sideloaded_file`? The dossier states the purpose of that check, but not its implementation. **Blocking:** No. **Needs:** Legacy source owner.
6. What are the autosave overwrite and insert details omitted from the truncated source? **Blocking:** No. **Needs:** Legacy source owner.
7. What are the block-directory search handler and response shape? **Blocking:** No. **Needs:** Legacy source owner.
8. Which of the detected 81 handlers beyond those described in the dossier are in scope, and what dynamic routes does source review confirm? **Blocking:** No. **Needs:** Product owner and legacy source owner.

```prd-envelope
{"acceptance_criteria":[{"criterion":"The service provides the specified core entity routes and /health, uses JWT Bearer authentication with role-based access control, and uses PostgreSQL exclusively with SQLAlchemy and psycopg or asyncpg.","evidence":["operator","HITL migration-scope decision","HITL database decision","HITL authentication decision"]},{"criterion":"Widgets routes, permissions, list, item, create, update and visible forced-delete behaviour match FR-2.","evidence":["class-wp-rest-widgets-controller.php:33-43","class-wp-rest-widgets-controller.php:67","class-wp-rest-widgets-controller.php:74","class-wp-rest-widgets-controller.php:81","class-wp-rest-widgets-controller.php:94-101","class-wp-rest-widgets-controller.php:115-128","class-wp-rest-widgets-controller.php:139-163","class-wp-rest-widgets-controller.php:178-203","class-wp-rest-widgets-controller.php:217-225","class-wp-rest-widgets-controller.php:238-240","class-wp-rest-widgets-controller.php:250-272","class-wp-rest-widgets-controller.php:282-284","class-wp-rest-widgets-controller.php:299-343","class-wp-rest-widgets-controller.php:356-358","class-wp-rest-widgets-controller.php:374-420"]},{"criterion":"ImageModel defaults and operations, crop decisions, ChoiceList initialization and ordering, random-choice handling, selection, and DefaultsList behaviour match FR-3.","evidence":["customize-models.js:40-52","customize-models.js:64-68","customize-models.js:74-90","customize-models.js:96-110","customize-models.js:118-127","customize-models.js:136-160","customize-models.js:183-185","customize-models.js:191-232","customize-models.js:240-287","customize-models.js:296-307","customize-models.js:314-331","customize-models.js:349-353"]},{"criterion":"AI Client model defaults, interface and parameter preparation, metadata lookup and merging, memoization, caching, and provider availability match FR-4.","evidence":["AbstractApiBasedModel.php:43","AbstractApiBasedModel.php:56","AbstractApiBasedModel.php:63-128","ApiBasedModelInterface.php:26-34","AbstractApiBasedModelMetadataDirectory.php:47-105","AbstractApiBasedModelMetadataDirectory.php:117","AbstractApiBasedModelMetadataDirectory.php:133-152","ListModelsApiBasedProviderAvailability.php:41-50"]},{"criterion":"Abilities category and list pagination, routes, validation, permissions, filters, response fields, links, and schemas match FR-5.1 through FR-5.3.","evidence":["class-wp-rest-abilities-v1-categories-controller.php:27-77","class-wp-rest-abilities-v1-categories-controller.php:61-68","class-wp-rest-abilities-v1-categories-controller.php:89-137","class-wp-rest-abilities-v1-categories-controller.php:151-158","class-wp-rest-abilities-v1-categories-controller.php:172-186","class-wp-rest-abilities-v1-categories-controller.php:198-267","class-wp-rest-abilities-v1-categories-controller.php:283-296","class-wp-rest-abilities-v1-list-controller.php:27-77","class-wp-rest-abilities-v1-list-controller.php:89-108","class-wp-rest-abilities-v1-list-controller.php:112-157","class-wp-rest-abilities-v1-list-controller.php:169-204","class-wp-rest-abilities-v1-list-controller.php:216-248","class-wp-rest-abilities-v1-list-controller.php:270-349","class-wp-rest-abilities-v1-list-controller.php:369-374"]},{"criterion":"Ability run routing, method and permission rules, input locations and extraction, execution results, and deprecated sanitizer behaviour match FR-5.4 through FR-5.6.","evidence":["class-wp-rest-abilities-v1-run-controller.php:47-74","class-wp-rest-abilities-v1-run-controller.php:90-111","class-wp-rest-abilities-v1-run-controller.php:128-154","class-wp-rest-abilities-v1-run-controller.php:168-249","class-wp-rest-abilities-v1-run-controller.php:261-289","class-wp-rest-abilities-v1-run-controller.php:273-289","class-wp-rest-abilities-v1-run-controller.php:299-307","class-wp-rest-abilities-v1-run-controller.php:318-330"]},{"criterion":"Application-password routes, permission checks, create and update sequences, list behaviour, and delete-all response match FR-6.","evidence":["class-wp-rest-application-passwords-controller.php:24-27","class-wp-rest-application-passwords-controller.php:49-92","class-wp-rest-application-passwords-controller.php:112-125","class-wp-rest-application-passwords-controller.php:145-178","class-wp-rest-application-passwords-controller.php:209-222","class-wp-rest-application-passwords-controller.php:235-282","class-wp-rest-application-passwords-controller.php:292-305","class-wp-rest-application-passwords-controller.php:318-355","class-wp-rest-application-passwords-controller.php:366-410"]},{"criterion":"Attachment routes, sideload and finalize validation, metadata, and create URL restrictions match FR-7.","evidence":["class-wp-rest-attachments-controller.php:35-73","class-wp-rest-attachments-controller.php:84-113","class-wp-rest-attachments-controller.php:115-165","class-wp-rest-attachments-controller.php:168","class-wp-rest-attachments-controller.php:180","class-wp-rest-attachments-controller.php:186-269","class-wp-rest-attachments-controller.php:273","class-wp-rest-attachments-controller.php:291-341"]},{"criterion":"Autosave construction, routes, permissions, create and revision comparison rules, and reads match FR-8.","evidence":["class-wp-rest-autosaves-controller.php:59-138","class-wp-rest-autosaves-controller.php:161-173","class-wp-rest-autosaves-controller.php:190-200","class-wp-rest-autosaves-controller.php:213-268","class-wp-rest-autosaves-controller.php:280-298","class-wp-rest-autosaves-controller.php:320-333","class-wp-rest-autosaves-controller.php:353-359","class-wp-rest-autosaves-controller.php:387-416"]},{"criterion":"Block-directory search routing and permission requirements match FR-9.","evidence":["class-wp-rest-block-directory-controller.php:35-47"]}],"open_questions":[{"question":"What exact PostgreSQL schema, columns, indexes, and relationships are required beyond the fields and entities specified here?","blocking":false,"needs":"Product and database owners"},{"question":"What are the behaviours of widget permissions_check, save_widget, retrieve_widgets, and prepare_item_for_response methods, and the non-force delete path?","blocking":false,"needs":"Legacy source owner"},{"question":"What are the abilities list controller’s collection-parameter definitions beyond those visible in the dossier?","blocking":false,"needs":"Legacy source owner"},{"question":"What are the application-password single-item delete, preparation, and schema behaviours?","blocking":false,"needs":"Legacy source owner"},{"question":"What are the attachment create, sideload, finalize, edit, and post-process handler and permission behaviours omitted from the truncated source, including the implementation of the finalize check against _wp_sideloaded_file?","blocking":false,"needs":"Legacy source owner"},{"question":"What are the autosave overwrite and insert details omitted from the truncated source?","blocking":false,"needs":"Legacy source owner"},{"question":"What are the block-directory search handler and response shape?","blocking":false,"needs":"Legacy source owner"},{"question":"Which of the detected 81 handlers beyond those described in the dossier are in scope, and what dynamic routes does source review confirm?","blocking":false,"needs":"Product owner and legacy source owner"}]}
```

## Tracked open questions

Answer at this gate with one line per question: `Q<n>: <answer>`. Only an explicit answer closes a question.

| ID | Question | Blocking | Status | Answer |
|---|---|---|---|---|
| Q1 | The matrix says MySQL is Keep but the target stack is PostgreSQL. Which database does the migrated system use? | yes | open |  |
| Q2 | The authentication target is blank. What replaces the legacy auth layer? | yes | open |  |
| Q3 | Widgets permissions_check, save_widget, retrieve_widgets, prepare_item_for_response and non-force delete were not visible. | yes | open |  |
| Q4 | Abilities list controller category, namespace, meta and has_required_capabilities param definitions were truncated. | no | open |  |
| Q5 | Application passwords single-item delete and the preparation and schema methods were not visible. | no | open |  |
| Q6 | Attachments create, sideload, finalize, edit and post-process handlers and permission checks were not visible, including the _wp_sideloaded_file check. | yes | open |  |
| Q7 | Autosaves overwrite and insert logic was not visible. | no | open |  |
| Q8 | The block directory search handler and response shape were not provided. | no | open |  |
| Q9 | No database schema or tables were provided, so column-level data model requirements cannot be written. | yes | open |  |
| Q10 | Only 600 of 4847 files were parsed. Are the remaining routes (including dynamic ones) in scope? | no | open |  |
| Q11 | Confirm that PostgreSQL replaces MySQL while the logical schema is kept. | no | open |  |
| Q12 | Which authentication mechanism (session, token or other) does the replacement auth layer use? | no | open |  |
| Q13 | Widgets: permissions_check, save_widget, retrieve_widgets, prepare_item_for_response and the non-force delete were not visible. | no | open |  |
| Q14 | Application passwords: the single-item delete and the preparation and schema methods were not visible. | no | open |  |
| Q15 | Attachments: the create, sideload, finalize, edit and post-process handlers and permission checks were not visible, including the finalize check against _wp_sideloaded_file. | no | open |  |
| Q16 | Autosaves: the overwrite and insert logic was not visible. | no | open |  |
| Q17 | Block directory: the search handler and response shape were not provided. | no | open |  |
| Q18 | What are the database tables and columns? None were provided. | no | open |  |
| Q19 | Are the 81 file-routed handlers beyond those in the dossier, including dynamic routes, in scope for this PRD? | no | open |  |
| Q20 | Confirm that PostgreSQL replaces MySQL while the logical schema is kept; no schema was provided. | no | open |  |
| Q21 | Which credential mechanism (session, token or other) does the replacement auth layer use? | no | open |  |
| Q22 | Abilities list controller: the category, namespace, meta and has_required_capabilities param definitions were truncated. | no | open |  |
| Q23 | What are the database tables and columns? | no | open |  |
| Q24 | What authentication mechanism should replace the existing one? The matrix’s authentication target is blank. | no | open |  |
| Q25 | What are the exact database tables and columns for the retained schema? | no | open |  |
| Q26 | What are the Widgets controller’s generic permissions_check, save_widget, retrieve_widgets and prepare_item_for_response behaviours? What is the non-force delete path? | no | open |  |
| Q27 | What are the remaining Abilities list collection-parameter definitions beyond the visible parameters? | no | open |  |
| Q28 | What are the Application passwords single-item delete, preparation and schema behaviours? | no | open |  |
| Q29 | What are the Attachments create, sideload, finalize, edit and post-process handlers and permission checks, including the finalize check against _wp_sideloaded_file? | no | open |  |
| Q30 | What are the Autosaves overwrite and insert details omitted by the truncated source? | no | open |  |
| Q31 | What are the Block directory search handler and response shape? | no | open |  |
| Q32 | Which of the 81 file-routed handlers beyond those covered by the dossier are in scope, and what are their confirmed dynamic routes? | no | open |  |
| Q33 | What exact PostgreSQL schema, columns, indexes, and relationships are required beyond the fields and entities specified here? | no | open |  |
| Q34 | What are the behaviours of the widget permissions_check, save_widget, retrieve_widgets, and prepare_item_for_response methods, and the non-force delete path? | no | open |  |
| Q35 | What are the abilities list controller’s collection-parameter definitions beyond those visible in the dossier? | no | open |  |
| Q36 | What are the application-password single-item delete, preparation, and schema behaviours? | no | open |  |
| Q37 | What are the attachment create, sideload, finalize, edit, and post-process handler and permission behaviours omitted from the truncated source, including the finalize check against _wp_sideloaded_file | no | open |  |
| Q38 | What are the autosave overwrite and insert details omitted from the truncated source? | no | open |  |
| Q39 | What are the block-directory search handler and response shape? | no | open |  |
| Q40 | Which of the detected 81 handlers beyond those described in the dossier are in scope, and what dynamic routes does source review confirm? | no | open |  |
| Q41 | What PostgreSQL schema, columns, indexes, and relationships are required beyond the specified entities and fields? | no | open |  |
| Q42 | What are the widget permissions_check, save_widget, retrieve_widgets, and prepare_item_for_response behaviours, and the non-force delete path? | no | open |  |
| Q43 | What are the omitted attachment handler and permission behaviours, including the implementation of the _wp_sideloaded_file check? | no | open |  |
| Q44 | Which detected handlers beyond those described in the dossier are in scope, and which dynamic routes does source review confirm? | no | open |  |
| Q45 | What are the attachment create, sideload, finalize, edit, and post-process handler and permission behaviours omitted from the truncated source, including the implementation of the finalize check again | no | open |  |
| Q46 | What are the behaviours of widget permissions_check, save_widget, retrieve_widgets, and prepare_item_for_response methods, and the non-force delete path? | no | open |  |


## 🐟 EGM Goldfish Review

EGM Goldfish Review: CHANGES REQUESTED
Blocking findings: 16, Advisory findings: 12

Blocking Issues:
- [egm-design] [BLOCKING] The specification makes PostgreSQL exclusive while also requiring compatibility with WordPress routes and beh
- [egm-design] [BLOCKING] The scope is not bounded enough to deliver or verify: it requires core entity routes and ports 81 detected ha
- [egm-design] [BLOCKING] Replacing WordPress cookie/nonce authentication with JWT and role-based access control is not specified suffi
- [egm-design] [BLOCKING] The API compatibility requirement is underspecified for routes whose request/response schemas, status codes, 
- [egm-design] [BLOCKING] Attachment sideload/finalize integrity is explicitly unresolved: the specification describes a check intended
- [egm-design] [BLOCKING] Application-password creation exposes plaintext in its response, but the specification does not define transp
- [egm-design] [ADVISORY] The named dependencies and database access approach are not settled: SQLAlchemy, psycopg or asyncpg, PyJWT, a
- [egm-design] [ADVISORY] The ingest findings report card-like data, emails, and credential-shaped strings. Although correctly marked n
- [egm-implementation-readiness] [BLOCKING] **Core API scope is not actionable:** FR-1 promises routes for posts, pages, users, comments, categories, tag
- [egm-implementation-readiness] [BLOCKING] **Authentication and authorization rules are underspecified:** JWT issuance, claims, expiry, signing/rotation

# Business-Rule Dossier: WordPress REST API, Customizer Header Models and PHP AI Client

## 1. Widgets REST controller (`wp/v2/widgets`)

Source truncated at line 421. `permissions_check`, `save_widget`, `retrieve_widgets`, `prepare_item_for_response` and the rest of `delete_item` are not visible, so their rules are not covered.

### Routing and parameters
- The controller is mounted at `wp/v2/widgets`. Batching is allowed for `v1` only. [class-wp-rest-widgets-controller.php:33-43, 67, 101]
- The item route matches ids against `[\w\-]+`. [class-wp-rest-widgets-controller.php:74]
- The item GET `context` defaults to `view`. [class-wp-rest-widgets-controller.php:81]
- DELETE takes an optional boolean `force`. [class-wp-rest-widgets-controller.php:94-98]

### Permissions
- **List permission** is granted if any of these holds, in this order: [class-wp-rest-widgets-controller.php:115-128]
  - the requested `sidebar` has `show_in_rest`
  - any registered sidebar has `show_in_rest`
  - the generic `permissions_check` passes
- A sidebar is publicly readable only if its `show_in_rest` is non-empty. [class-wp-rest-widgets-controller.php:199-203]
- **Single-item read permission:** allowed if the widget's sidebar is `show_in_rest`, otherwise `permissions_check`. [class-wp-rest-widgets-controller.php:178-189]
- Create, update and delete permissions all delegate to `permissions_check`. [class-wp-rest-widgets-controller.php:238-240, 282-284, 356-358]

### Handlers
- **`get_items`:**
  - A HEAD request returns an empty response immediately. [class-wp-rest-widgets-controller.php:139-142]
  - The `sidebar` filter is a strict `!==` match. [class-wp-rest-widgets-controller.php:150-152]
  - If `permissions_check` fails, only `show_in_rest` sidebars are listed. [class-wp-rest-widgets-controller.php:147, 154-156]
  - Widgets whose response preparation errors are silently skipped. [class-wp-rest-widgets-controller.php:161-163]
- **`get_item`:** returns 404 `rest_widget_not_found` if the widget is in no sidebar. [class-wp-rest-widgets-controller.php:217-225]
- **`create_item`:** [class-wp-rest-widgets-controller.php:250-272]
  - saves the widget into the requested `sidebar` and returns the save error if there is one
  - assigns the widget to that sidebar
  - forces `context=edit`
  - responds 201
- **`update_item`:**
  - It calls `wp_get_sidebars_widgets()` and then `retrieve_widgets()` first, as a batch-request workaround so widgets are not wrongly moved to `wp_inactive_widgets` (trac #53657). [class-wp-rest-widgets-controller.php:299-310]
  - It returns 404 only when there is no sidebar and the widget is a registered `WP_Widget` object. Non-`WP_Widget` widgets may have no sidebar. [class-wp-rest-widgets-controller.php:315-324]
  - It saves only if `instance` or `form_data` is present, and returns the save error if there is one. [class-wp-rest-widgets-controller.php:326-334]
  - It reassigns the sidebar only if the `sidebar` param is present and differs from the current one. [class-wp-rest-widgets-controller.php:336-341]
  - It forces `context=edit`. [class-wp-rest-widgets-controller.php:343]
- **`delete_item`:**
  - It applies the same batch workaround as update. [class-wp-rest-widgets-controller.php:374-385]
  - It returns 404 `rest_widget_not_found` if the widget is in no sidebar. [class-wp-rest-widgets-controller.php:390-396]
  - It forces `context=edit`. [class-wp-rest-widgets-controller.php:398]
  - With `force`, it builds the response before deletion and parses the widget id into `id_base`. [class-wp-rest-widgets-controller.php:400-404]
  - It then overwrites `$_POST` and `$_REQUEST` with a simulated delete payload, fires the `delete_widget` action, and calls the registered widget update callback. [class-wp-rest-widgets-controller.php:406-420]
  - The non-force path (move to inactive sidebar) is not visible in the provided source.

## 2. Customizer header image models (`wp-includes/js/customize-models.js`)

### `ImageModel`
- **Defaults:** attachment_id 0, empty url and thumbnail, timestamp now, empty choice, `selected=false`, `random=false`. [customize-models.js:40-52]
- **`hide`:** clears `choice` and sets both `header_image` and `header_image_data` to `'remove-header'`. [customize-models.js:64-68]
- **`destroy`:**
  - If the image is the current header (current id truthy and equal), it triggers `hide` on the current header first. [customize-models.js:74-81]
  - It posts `custom-header-remove` with the remove nonce, `wp_customize=on`, the theme stylesheet and the attachment id. [customize-models.js:83-88]
  - It triggers `destroy` on the model. [customize-models.js:90]
- **`save`:** [customize-models.js:96-110]
  - A random choice sets both settings to `header.random`.
  - A default image (has `defaultName`) sets `header_image` to the url and `header_image_data` to `defaultName`.
  - An uploaded image sets `header_image` to the url and `header_image_data` to the whole header object.
  - It then triggers `control:setImage` on the combined list.
- **`importImage`:** does nothing if `attachment_id` is undefined, otherwise posts `custom-header-add` with the add nonce. [customize-models.js:118-127]
- **`shouldBeCropped`** returns false (no crop) when any of these holds: [customize-models.js:136-154]
  - width and height are both flexible
  - width is flexible and the theme height equals the image height
  - height is flexible and the theme width equals the image width
  - the theme dimensions exactly equal the image dimensions
- It also returns false when the image width is `<=` the theme width, and true otherwise. [customize-models.js:156-160]

### `ChoiceList` and `DefaultsList`
- **`ChoiceList` ordering:** newest timestamp first. [customize-models.js:183-185]
- **`ChoiceList.initialize`:** [customize-models.js:191-232]
  - The type defaults to `uploaded` and the data defaults to the uploaded headers.
  - The current choice has its http(s) protocol stripped.
  - If the current header is a random choice, the current value becomes the raw `header_image` setting.
  - Items without `attachment_id` get `defaultName` set to their index.
  - A missing timestamp becomes 0.
  - `choice` is the url's filename.
  - An item is `selected` if its protocol-stripped url equals the current choice.
  - Items are added silently, and the random choice is added only if the list is non-empty.
- A random choice matches `^random-(uploaded|default)-image$`. [customize-models.js:296-298]
- **`maybeRemoveOldCrop`:** on add, if another model has the same non-empty `attachment_id`, the older one is removed. [customize-models.js:240-256]
- **`maybeAddRandomChoice`:** adds the random choice when the collection size is exactly 1. [customize-models.js:262-265]
- **Random choice:** [customize-models.js:273-287]
  - It is named `random-<type>-image`, with timestamp 0 and size 245×41.
  - It is selected if `initialChoice` matches the type.
- The list title is hidden when there are fewer than 2 items. [customize-models.js:305-307]
- **Selection:** `setImage` deselects all and selects the given model. `removeImage` deselects all. [customize-models.js:314-331]
- **`DefaultsList`:** sets type `default` and the theme's default header data, then runs the parent initialize. [customize-models.js:349-353]

## 3. PHP AI Client: API-based provider implementation

### `AbstractApiBasedModel`
- The default model config is an empty `ModelConfig`, and the request options default to null. [AbstractApiBasedModel.php:43, 56]
- `prepareFunctionParametersForRequest` returns the declaration's parameters unchanged by default. Subclasses may override it, and providers must call it when building tool payloads. [AbstractApiBasedModel.php:112-128]
- Everything else is plain getters and setters. The public accessors are `final`. [AbstractApiBasedModel.php:63-110]

### `ApiBasedModelInterface`
- It declares only `setRequestOptions` and `getRequestOptions` (nullable). [ApiBasedModelInterface.php:26, 34]

### `AbstractApiBasedModelMetadataDirectory`
- **Lookup order:** explicit model metadata wins over the provider list for `getModelMetadata` and `hasModelMetadata`. [AbstractApiBasedModelMetadataDirectory.php:58-82]
- `getModelMetadata` throws `InvalidArgumentException` ("No model with ID %s was found in the provider") if the id is in neither source. [AbstractApiBasedModelMetadataDirectory.php:78-80]
- `listModelMetadata` merges explicit entries over the listed ones by id and returns a reindexed list. [AbstractApiBasedModelMetadataDirectory.php:47-52]
- **Explicit lookups** are memoized per request. Misses are cached as null, and only unchecked ids trigger `createModelMetadataForExplicitModelIds`. Null entries are filtered from results. [AbstractApiBasedModelMetadataDirectory.php:91-105]
- By default there is no explicit metadata. Providers may override this to avoid a live list request. [AbstractApiBasedModelMetadataDirectory.php:149-152]
- The provider model list is cached for 86400 s (24 h). [AbstractApiBasedModelMetadataDirectory.php:117]
- The cache key is `ai_client_<AiClient::VERSION>_<md5(class)>`, so it is per provider class and per library version. [AbstractApiBasedModelMetadataDirectory.php:133-136]

### `ListModelsApiBasedProviderAvailability`
- A provider counts as configured iff listing its model metadata succeeds. Any `Exception` means not configured, and the check returns false instead of propagating. [ListModelsApiBasedProviderAvailability.php:41-50]

## 4. Abilities REST API (`wp-abilities/v1`)

Shared rules for the categories and list controllers come first, then each controller's own rules, then the run controller.

### 4.1 Shared pagination (categories and list controllers)
- `total = count(all categories)` and `max_pages = (int) ceil(total / per_page)`. All categories are loaded, then sliced in memory. [class-wp-rest-abilities-v1-categories-controller.php:89-95]
- A HEAD request returns an empty array body but still sends the pagination headers. [class-wp-rest-abilities-v1-categories-controller.php:97-98, 112-113]
- If `page > max_pages`, the item list is empty. This is explicitly to avoid integer overflow in the offset. [class-wp-rest-abilities-v1-categories-controller.php:100-101]
- Headers `X-WP-Total` and `X-WP-TotalPages` are always sent as strings. [class-wp-rest-abilities-v1-categories-controller.php:112-113]
- Link base is the collection URL plus the url-encoded original query params. [class-wp-rest-abilities-v1-categories-controller.php:115-119]
- `prev` link is sent only when `page > 1`. Its target is `page-1`, clamped to `max(1, max_pages)` when that exceeds `max_pages`. [class-wp-rest-abilities-v1-categories-controller.php:121-131]
- `next` link is sent only when `page < max_pages`. [class-wp-rest-abilities-v1-categories-controller.php:133-137]
- The list controller applies the same rules (`max_pages = (int) ceil(total / per_page)`, HEAD returns an empty body, a page beyond the last returns empty items, both headers are sent, the `prev` link is clamped to `max(1, max_pages)`, and a `next` link is sent only when `page < max_pages`). [class-wp-rest-abilities-v1-list-controller.php:112-157]
- In the list controller, `page` has default 1 and min 1. [class-wp-rest-abilities-v1-list-controller.php:369-374]

### 4.2 Categories controller (`categories`)
- Namespace `wp-abilities/v1`, base `categories`. Read-only routes: a collection GET and a single-item GET. [class-wp-rest-abilities-v1-categories-controller.php:27-77]
- Item `slug` must match `^[a-z0-9]+(?:-[a-z0-9]+)*$`: lowercase alphanumerics in hyphen-separated groups, with no leading, trailing or doubled hyphens. [class-wp-rest-abilities-v1-categories-controller.php:61-68]
- Collection params: `page` is an integer, default 1, min 1. `per_page` is an integer, default 50, min 1, max 100. `context` defaults to `view`. [class-wp-rest-abilities-v1-categories-controller.php:283-296]
- **Permissions:** both list and item require `current_user_can('read')`. There is no per-category check. [class-wp-rest-abilities-v1-categories-controller.php:172-186]
- **Item lookup** returns 404 `rest_ability_category_not_found` if the category does not exist. [class-wp-rest-abilities-v1-categories-controller.php:151-158]
- **Response shape:**
  - Fields are `slug`, `label`, `description` and `meta`, plus any registered additional fields. The result is filtered by `context` (default `view`). [class-wp-rest-abilities-v1-categories-controller.php:198-207]
  - Links `self`, `collection` and `abilities` (the abilities list filtered by `category=<slug>`) are added only when `_links` or `_embedded` is among the requested fields. [class-wp-rest-abilities-v1-categories-controller.php:211-226]
  - Schema: all properties are readonly. `slug` and `label` appear in the view, edit and embed contexts. `description` and `meta` appear only in view and edit. [class-wp-rest-abilities-v1-categories-controller.php:244-267]

### 4.3 List controller (`abilities`)

Truncated input. The file ends mid-array at line 376 (inside `get_collection_params`). Params beyond `context`, `page` and the start of `per_page` (including `category`, `namespace`, `meta` and `has_required_capabilities` definitions) cannot be extracted.

- Namespace `wp-abilities/v1`, base `abilities`. Read-only routes: a collection GET and a single-item GET. [class-wp-rest-abilities-v1-list-controller.php:27-77]
- Item `name` must match `^[a-zA-Z0-9\-\/]+$`: letters, digits, hyphens and slashes, so namespaced names like `ns/name` are allowed. [class-wp-rest-abilities-v1-list-controller.php:61-68]
- **Permissions:** both list and item require `current_user_can('read')`. Per-ability capabilities are only checked on run. [class-wp-rest-abilities-v1-list-controller.php:190-204]
- **Filtering (collection):**
  - The query always forces `meta.show_in_rest = true`, so abilities not exposed to REST are never listed. [class-wp-rest-abilities-v1-list-controller.php:89-91]
  - `category` and `namespace` are applied only when non-empty. [class-wp-rest-abilities-v1-list-controller.php:93-99]
  - Caller `meta` is merged under the forced `show_in_rest`, so the forced value wins. A caller cannot use `meta` to reveal abilities hidden from REST. [class-wp-rest-abilities-v1-list-controller.php:101-104]
  - A truthy `has_required_capabilities` sets the query flag to `true`. [class-wp-rest-abilities-v1-list-controller.php:106-108]
- **Item lookup** returns 404 `rest_ability_not_found` if the ability does not exist or its `show_in_rest` meta is falsy. Hidden abilities are indistinguishable from missing ones. [class-wp-rest-abilities-v1-list-controller.php:169-176]
- **Response shape:**
  - Fields are `name`, `label`, `description`, `category`, `required_capabilities`, `input_schema`, `output_schema` and `meta`. Input and output schemas pass through `wp_prepare_json_schema_for_client`. The result is filtered by `context` (default `view`). [class-wp-rest-abilities-v1-list-controller.php:216-229]
  - Links `self` and `collection` are added only when `_links` or `_embedded` is requested. `wp:action-run` (the `/run` URL) is added with them. [class-wp-rest-abilities-v1-list-controller.php:234-248]
  - Schema: all properties are readonly.
    - `description`, `required_capabilities`, `input_schema`, `output_schema` and `meta` appear only in view and edit.
    - `name`, `label` and `category` also appear in embed.
    [class-wp-rest-abilities-v1-list-controller.php:270-349]
  - `meta.annotations` has nullable booleans `readonly`, `destructive`, `idempotent` and `open_world`, and allows additional properties. `meta.public` is a boolean. [class-wp-rest-abilities-v1-list-controller.php:319-345]

### 4.4 Run controller (`abilities/{name}/run`)

**Routing and validation**
- Route is `abilities/{name}/run`. `name` is a non-greedy match of `[a-zA-Z0-9\-\/]+`, so names may contain slashes. [class-wp-rest-abilities-v1-run-controller.php:47-54]
- All HTTP methods are registered. Method restrictions are enforced at request time because abilities and their annotations are not known at route registration. [class-wp-rest-abilities-v1-run-controller.php:57-64]
- `data_processing` is false. The result is served as returned (object, array or scalar), unaffected by `_fields`, `_embed` or links. [class-wp-rest-abilities-v1-run-controller.php:69-74]
- `input` accepts integer, number, boolean, string, array, object or null. Default is null, and sanitisation is disabled so the raw value is kept. [class-wp-rest-abilities-v1-run-controller.php:299-307]

**HTTP method by annotation (`validate_request_method`)**
- Default allowed method is POST. [class-wp-rest-abilities-v1-run-controller.php:128]
- `readonly` truthy means GET only. This is checked first and takes precedence. [class-wp-rest-abilities-v1-run-controller.php:129-130]
- `destructive` and `idempotent` both truthy means PUT (update) or DELETE (delete). [class-wp-rest-abilities-v1-run-controller.php:131-138]
- Any other method returns 405 `rest_ability_invalid_method`. The message depends on the rule that applied: update-requires-POST, read-only-requires-GET, or PUT/DELETE for idempotent destructive abilities. [class-wp-rest-abilities-v1-run-controller.php:140-154]

**Permission check (`check_ability_permissions`), in order**
1. 404 `rest_ability_not_found` if the ability is missing or its `show_in_rest` meta is falsy. [class-wp-rest-abilities-v1-run-controller.php:168-175]
2. HTTP method must match the annotations, otherwise the 405 error above. [class-wp-rest-abilities-v1-run-controller.php:177-183]
3. POST or PUT with `input` in the query string returns 400 `rest_ability_invalid_input_location`. This stops a silent run with default input. [class-wp-rest-abilities-v1-run-controller.php:185-200]
4. DELETE with `input` in the JSON body or form body returns 400 `rest_ability_invalid_input_location`. [class-wp-rest-abilities-v1-run-controller.php:201-210]
5. Input is prepared with `$ability->prepare_input`. On a `WP_Error`, a status of 400 is added only if none is already set. [class-wp-rest-abilities-v1-run-controller.php:212-215, 242-249]
6. `$ability->check_permissions($input)` runs on the prepared input.
   - A `WP_Error` result gets `status = rest_authorization_required_code()` added and is returned.
   - A falsy result returns `rest_ability_cannot_execute` with the same status code (401 if logged out, 403 if logged in).
   - Otherwise access is granted.
   [class-wp-rest-abilities-v1-run-controller.php:217-230]

**Execution**
- `execute_ability` returns 404 `rest_ability_not_found` if the ability is missing. It does not recheck `show_in_rest` and relies on the permission callback. [class-wp-rest-abilities-v1-run-controller.php:90-97]
- Input is passed to `$ability->execute`. A `WP_Error` result is returned unchanged. [class-wp-rest-abilities-v1-run-controller.php:99-103]
- Successful results go through `wp_prepare_json_value_for_client` against the output schema. This keeps empty objects as objects (not `[]`), including nested ones. [class-wp-rest-abilities-v1-run-controller.php:105-111]

**Input extraction**
- GET and DELETE read `input` from the query string, defaulting to null. [class-wp-rest-abilities-v1-run-controller.php:261-265]
- POST and PUT read `input` from the JSON body first, then the form body, defaulting to null. [class-wp-rest-abilities-v1-run-controller.php:267-270]

**Deprecated**
- `sanitize_input_for_ability` is deprecated since 7.2.0. It triggers a deprecation notice, returns the input unchanged, and is no longer registered as a sanitizer. [class-wp-rest-abilities-v1-run-controller.php:273-289]

**Schema**
- Execution schema is an object with one readonly `result` property. Its type can be any JSON type, and it appears in view and edit. [class-wp-rest-abilities-v1-run-controller.php:318-330]

## 5. Application passwords REST controller

Source truncated at line 416, so the single-item delete check/handler and the preparation/schema methods are not visible.

### Routing
- Routes are nested under a user: `user_id` must be digits or `me`. The single-item route takes a `uuid` made of word characters or `-`. [class-wp-rest-application-passwords-controller.php:24-27,76-78]
- An `/introspect` route returns the current item, with `context` defaulting to `view`. [class-wp-rest-application-passwords-controller.php:60-74]
- Create args derive from the item schema, and update args from the EDITABLE variant. [class-wp-rest-application-passwords-controller.php:49,92]

### Permissions
- Every permission check first resolves the target user via `get_user()` and returns its `WP_Error` unchanged if resolution fails. [class-wp-rest-application-passwords-controller.php:112-117,165-170,209-214,292-297,366-371]
- Permission checks use per-action capabilities against the target user's ID. A denial returns a `WP_Error` with status `rest_authorization_required_code()`:
  - list: `list_app_passwords` → `rest_cannot_list_application_passwords` [class-wp-rest-application-passwords-controller.php:119-125]
  - read: `read_app_password` plus the uuid → `rest_cannot_read_application_password` [class-wp-rest-application-passwords-controller.php:172-178]
  - create: `create_app_password` → `rest_cannot_create_application_passwords` [class-wp-rest-application-passwords-controller.php:216-222]
  - edit: `edit_app_password` plus the uuid → `rest_cannot_edit_application_password` [class-wp-rest-application-passwords-controller.php:299-305]
  - delete all: `delete_app_passwords` → `rest_cannot_delete_application_passwords` [class-wp-rest-application-passwords-controller.php:373-379]

### Handlers
- Create sequence, with an early return on any `WP_Error`: [class-wp-rest-application-passwords-controller.php:235-282]
  1. Resolve the user.
  2. Prepare the item for the database.
  3. Call `create_new_application_password` with slashed data.
  4. Re-read the stored item by the new uuid.
  5. Add `new_password` (the plaintext, chunked via `chunk_password`). This is the only place the plaintext is exposed.
  6. Update additional fields.
  7. Fire `rest_after_insert_application_password` with `creating=true`.
  8. Force `context=edit`.
  9. Return status 201 with a `Location` header set to the self link.
- Update sequence: [class-wp-rest-application-passwords-controller.php:318-355]
  1. Resolve the user.
  2. Fetch the existing password (the error is propagated if it is missing).
  3. Prepare the item for the database.
  4. Call `update_application_password` by uuid with slashed data.
  5. Update additional fields.
  6. Re-read the item.
  7. Fire the same action with `creating=false`.
  8. Force `context=edit`.
- List returns every password of the user, each prepared and collected. [class-wp-rest-application-passwords-controller.php:145-154]
- Delete-all returns `{deleted: true, count: N}`. A `WP_Error` from the deletion is propagated. [class-wp-rest-application-passwords-controller.php:399-410]

## 6. Attachments REST controller

Source truncated at line 354, so the handlers for create, sideload, finalize, edit and post-process, and the permission checks, are not visible.

### Routes
- Batching is disabled for attachments. [class-wp-rest-attachments-controller.php:35,168,273]
- `post-process` accepts POST with `action` required and restricted to `create-image-subsizes`. [class-wp-rest-attachments-controller.php:84-103]
- An `edit` route is guarded by `edit_media_item_permissions_check`. [class-wp-rest-attachments-controller.php:104-113]
- The `sideload` and `finalize` routes exist only when `wp_is_client_side_media_processing_enabled()` is true. [class-wp-rest-attachments-controller.php:115-277]
- Finalize uses the same permission check as edit. [class-wp-rest-attachments-controller.php:180]

### Sideload
- `image_size` is required and is either a string or an array. Each item is a non-empty string and the array has at least one item. [class-wp-rest-attachments-controller.php:129-138]
- `image_size` is validated in two steps. Schema validation runs first, then every name is checked against the sizes registered at request time, not at route registration. [class-wp-rest-attachments-controller.php:139-159]
- `convert_format` is boolean and defaults to true. [class-wp-rest-attachments-controller.php:161-165]
- Sideload records each file name it creates in the post meta `_wp_sideloaded_file`, one row per value. Finalize is meant to confirm that stored sub-sizes were produced by sideload, so client-supplied names cannot point at another attachment's files. The check itself is not in the visible source. [class-wp-rest-attachments-controller.php:60-73]
- The source-format original (for example HEIC kept beside its JPEG) uses the size token `source_original` and the meta key `source_image`. [class-wp-rest-attachments-controller.php:37-58]

### Finalize
- `sub_sizes` is an array that defaults to empty and has at most 100 entries, to stop one name being repeated indefinitely. [class-wp-rest-attachments-controller.php:186-196]
- It validates the schema first, then each entry's `image_size` against registered sizes. The error path is reported as `param[index][image_size]`. [class-wp-rest-attachments-controller.php:203-229]
- Entry fields: [class-wp-rest-attachments-controller.php:230-269]
  - `image_size` is required.
  - `width`, `height` and `filesize` are integers ≥ 1.
  - `mime_type` must match `^image/.*`.
  - `file` and `original_image` are non-empty strings.

### Create
- Create args extend the parent's only for CREATABLE requests. [class-wp-rest-attachments-controller.php:291-296]
- Create adds `generate_sub_sizes` (boolean, default true) and `convert_format` (boolean, default true). [class-wp-rest-attachments-controller.php:298-308]
- Create adds `url` for sideloading an external image: [class-wp-rest-attachments-controller.php:310-341]
  - It is a string in uri format, sanitized with `sanitize_url`.
  - Schema validation runs first.
  - `wp_http_validate_url()` must then pass, otherwise the response is 400 `rest_invalid_url`. This blocks non-HTTP(S) schemes and private or local hosts (SSRF guard).

## 7. Autosaves REST controller

Source truncated at line 416, so the overwrite and insert logic is not visible.

### Construction, routes, schema
- The constructor falls back to the default posts controller and the default revisions controller when the post type defines none. Namespace defaults to `wp/v2`, and `parent_base` falls back to the post type name when `rest_base` is empty. [class-wp-rest-autosaves-controller.php:59-77]
- Routes are `/{parent_base}/{id}/autosaves` (GET, POST) and `/{parent_base}/{parent}/autosaves/{id}` (GET). The single GET is permissioned by the revisions controller's `get_item_permissions_check`. [class-wp-rest-autosaves-controller.php:88-138]
- Create args are the parent controller's EDITABLE args. [class-wp-rest-autosaves-controller.php:108]
- Schema extends the revision schema with a read-only `preview_link` (uri, edit context). [class-wp-rest-autosaves-controller.php:353-359]

### Permissions
- Listing requires a valid parent and the `edit_post` capability on it. Otherwise it returns `rest_cannot_read` with status `rest_authorization_required_code()`. [class-wp-rest-autosaves-controller.php:161-173]
- Create permission:
  - An empty `id` returns 404 `rest_post_invalid_id`. [class-wp-rest-autosaves-controller.php:190-198]
  - Otherwise it delegates to the parent controller's `update_item_permissions_check`. [class-wp-rest-autosaves-controller.php:200]

### Create
- It marks the request as an autosave by defining `DOING_AUTOSAVE`, unless `WP_RUN_CORE_TESTS` or `DOING_AUTOSAVE` is already defined. [class-wp-rest-autosaves-controller.php:213-215]
- It loads the parent post (error propagated) and builds the post data via the parent controller. [class-wp-rest-autosaves-controller.php:217-225]
- It checks the post lock with `wp_check_post_lock` to catch an author's stale open tab. [class-wp-rest-autosaves-controller.php:227-232]
- A post counts as a draft when its status is `draft` or `auto-draft`. [class-wp-rest-autosaves-controller.php:233]
- The parent post is updated directly only when it is a draft, the current user is its author, and no post lock is active. This path creates no revision. [class-wp-rest-autosaves-controller.php:239-253]
- In every other case a per-user autosave revision is created, with the request's `meta` cast to an array. [class-wp-rest-autosaves-controller.php:254-256]
- It returns the autosave with `context=edit`; errors from either path are propagated. [class-wp-rest-autosaves-controller.php:258-268]
- An autosave revision is created only if it differs from the saved post. The comparison is whitespace-normalized over the revision fields shared with the post. [class-wp-rest-autosaves-controller.php:387-396]
- Meta also counts as a difference when any revisioned meta key's new value (missing treated as `''`) is strictly unequal to the raw stored value. [class-wp-rest-autosaves-controller.php:398-411]
- There is one autosave per author. An existing one is overwritten. [class-wp-rest-autosaves-controller.php:413-416]

### Reads
- Get single:
  - Parent ≤ 0 returns 404 `rest_post_invalid_id`. [class-wp-rest-autosaves-controller.php:280-288]
  - No autosave returns 404 `rest_post_no_autosave`. [class-wp-rest-autosaves-controller.php:290-298]
- Get collection:
  - It returns an empty response early for HEAD requests. [class-wp-rest-autosaves-controller.php:320-323]
  - It includes only revisions whose `post_name` contains `{parent_id}-autosave`, fetched with `check_enabled=false`. [class-wp-rest-autosaves-controller.php:326-333]

## 8. Block directory REST controller

- Route: `GET wp/v2/block-directory/search`, with args from `get_collection_params()`. [class-wp-rest-block-directory-controller.php:35-47]
- Permission: the user needs both `install_plugins` and `activate_plugins`. Otherwise it returns `rest_block_directory_cannot_view` with `rest_authorization_required_code()` as the status. [class-wp-rest-block-directory-controller.php:58-65]
- Search: calls `plugins_api('query_plugins')` with `block`=`term`, `per_page` and `page`. [class-wp-rest-block-directory-controller.php:82-89]
- If the upstream API returns a `WP_Error`, status 500 is added and the error is returned as-is. [class-wp-rest-block-directory-controller.php:91-95]
- Plugins whose `blocks` is empty are skipped. [class-wp-rest-block-directory-controller.php:99-103]
- Only the first block of a plugin is mapped. [class-wp-rest-block-directory-controller.php:128-129]

### Field mapping
- `title` falls back to the plugin name when the block title is empty. [class-wp-rest-block-directory-controller.php:134]
- `description` is `short_description` trimmed to 30 words with a `...` suffix. [class-wp-rest-block-directory-controller.php:135]
- `rating` and `author_block_rating` are the 0-100 source value divided by 20, giving a 5-star scale. [class-wp-rest-block-directory-controller.php:137,140]
- `rating_count`, `active_installs` and `author_block_count` are cast to int. [class-wp-rest-block-directory-controller.php:138-139,141]
- `author` has HTML tags stripped. [class-wp-rest-block-directory-controller.php:142]
- `icon` is `icons['1x']`, defaulting to `'block-default'`. [class-wp-rest-block-directory-controller.php:143]
- `last_updated` is formatted as UTC `Y-m-d\TH:i:s`. `humanized_updated` is "`<human_time_diff>` ago". [class-wp-rest-block-directory-controller.php:144-149]

### Links and installed lookup
- `_links` are added only when `_links` or `_embedded` is in the requested fields. [class-wp-rest-block-directory-controller.php:156-158]
- Install link `https://api.w.org/install-plugin` points to `wp/v2/plugins?slug=<urlencoded slug>`. [class-wp-rest-block-directory-controller.php:172-176]
- Plugin link `https://api.w.org/plugin` is added only if the plugin is installed. It is embeddable and drops the last 4 characters (`.php`) of the plugin file. [class-wp-rest-block-directory-controller.php:178-185]
- Installed lookup: `get_plugins('/'.slug)`. Empty gives `''`, otherwise `slug/<first key>`. [class-wp-rest-block-directory-controller.php:198-207]

### Params and schema
- Params: `term` is a required string with `minLength` 1. `context` defaults to `view`. `search` is removed. The result passes through the `rest_block_directory_collection_params` filter. [class-wp-rest-block-directory-controller.php:307-328]
- Schema: every field is `view` context only. `icon` has `format: uri` and `last_updated` has `format: date-time`. [class-wp-rest-block-directory-controller.php:222-295]

## 9. Block patterns REST controllers

### Pattern categories (`GET wp/v2/block-patterns/categories`)
- Route: [class-wp-rest-block-pattern-categories-controller.php:35-46]
- Permission: allowed if the user has `edit_posts`, or `cap->edit_posts` on any post type with `show_in_rest`. Otherwise it returns `rest_cannot_view` with the authorization status code. [class-wp-rest-block-pattern-categories-controller.php:57-72]
- A `HEAD` request returns an empty response early. [class-wp-rest-block-pattern-categories-controller.php:84-87]
- Returns all registered categories from `WP_Block_Pattern_Categories_Registry`. [class-wp-rest-block-pattern-categories-controller.php:89-96]
- Output includes only `name`, `label` and `description`, and only when set and included in the requested fields. [class-wp-rest-block-pattern-categories-controller.php:110-116]
- `context` defaults to `view` and the response is filtered by it. [class-wp-rest-block-pattern-categories-controller.php:118-120]
- Schema: all fields are read-only strings available in `view`, `edit` and `embed`. [class-wp-rest-block-pattern-categories-controller.php:137-161]

### Patterns (`GET wp/v2/block-patterns/patterns`)
- Route: [class-wp-rest-block-patterns-controller.php:55-66]
- Permission: same rule as the categories controller (`edit_posts`, or edit capability on any REST-enabled post type). Otherwise `rest_cannot_view`. [class-wp-rest-block-patterns-controller.php:77-92]
- Remote patterns are loaded once per controller instance, before listing. Three loaders run: core-keyword patterns, featured patterns, and theme-requested patterns. [class-wp-rest-block-patterns-controller.php:105-112]
- Category migration map: `buttons`→`call-to-action`, `columns`→`text`, `query`→`posts`. [class-wp-rest-block-patterns-controller.php:33-37]
- Each pattern's categories are migrated before output. Patterns with no `categories`, or non-array categories, are left unchanged. Unmapped categories are kept. [class-wp-rest-block-patterns-controller.php:117,135-152]
- Pattern content is parsed, has pattern blocks resolved server-side, and is re-serialized before output. [class-wp-rest-block-patterns-controller.php:167-169]
- Key mapping from camelCase to snake_case: `viewportWidth`→`viewport_width`, `blockTypes`→`block_types`, `postTypes`→`post_types`, `templateTypes`→`template_types`. Other keys keep their names. [class-wp-rest-block-patterns-controller.php:172-185]
- A key is output only if it is set and included in the requested fields. [class-wp-rest-block-patterns-controller.php:187-191]
- `context` defaults to `view` and the response is filtered by it. [class-wp-rest-block-patterns-controller.php:193-195]
- Schema: all fields are read-only. `source` is limited to `core`, `plugin`, `theme`, `pattern-directory/core`, `pattern-directory/theme` or `pattern-directory/featured`. [class-wp-rest-block-patterns-controller.php:283-296]

## 10. Block renderer REST controller (`wp/v2/block-renderer/{name}`)

### Routing and args
- Route: `name` must match `[a-z0-9-]+/[a-z0-9-]+`. It accepts both GET and POST. [class-wp-rest-block-renderer-controller.php:39,48]
- Args: `context` defaults to `view`. `post_id` is an integer. `attributes` is an object defaulting to `[]`. [class-wp-rest-block-renderer-controller.php:52-56,90-93]
- `attributes` validation: checked against the block's registered attributes with `additionalProperties=false`, so unknown attributes are rejected. If the block is unregistered, validation passes and the request is rejected later in `get_item`. [class-wp-rest-block-renderer-controller.php:57-72]
- `attributes` sanitization uses the same schema. For an unregistered block it returns `true`. [class-wp-rest-block-renderer-controller.php:73-88]
  - Note: this sanitizer returns `true` rather than the value, so the attributes become `true` for an unknown block. That is harmless only because the block is 404'd afterwards.

### Permissions
- With `post_id` > 0: the post must exist and the user needs `edit_post` on it. Otherwise `block_cannot_read` ("not allowed to read blocks of this post") with the authorization status code. The global `$post` is set as a side effect. [class-wp-rest-block-renderer-controller.php:114-127]
- Without `post_id` (missing or ≤ 0): the user needs `edit_posts`. Otherwise `block_cannot_read`. [class-wp-rest-block-renderer-controller.php:128-138]

### Rendering
- With `post_id` > 0, the global `$post` is loaded and `setup_postdata()` is called. [class-wp-rest-block-renderer-controller.php:156-163]
- An unregistered block, or one that is not dynamic, returns a 404 `block_invalid` ("Invalid block."). [class-wp-rest-block-renderer-controller.php:165-176]
- It builds a block array with empty `innerBlocks`, `innerHTML` and `innerContent`, then calls `render_block()` so all filters apply. The response is `{rendered: <html>}`. [class-wp-rest-block-renderer-controller.php:178-194]
- Schema: `rendered` is a required string available only in `edit` context. [class-wp-rest-block-renderer-controller.php:209-221]

## 11. Cross-cutting notes
- No database queries appear in the block directory, block pattern and block renderer files, so the parameterised-query rule has nothing to apply to there. Persistence goes through WordPress APIs (`plugins_api`, `get_plugins`, registries).
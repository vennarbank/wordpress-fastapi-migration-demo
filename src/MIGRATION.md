# Migration Runbook (generated)

Source: https://github.com/WordPress/WordPress.git

Target stack: Python 3.11 + FastAPI + PostgreSQL

## Endpoint parity (deterministic scan)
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

## Open questions from the PRD (resolve before cutover)
- The matrix says MySQL is Keep but the target stack is PostgreSQL. Which database does the migrated system use?
- The authentication target is blank. What replaces the legacy auth layer?
- Widgets permissions_check, save_widget, retrieve_widgets, prepare_item_for_response and non-force delete were not visible.
- Abilities list controller category, namespace, meta and has_required_capabilities param definitions were truncated.
- Application passwords single-item delete and the preparation and schema methods were not visible.
- Attachments create, sideload, finalize, edit and post-process handlers and permission checks were not visible, including the _wp_sideloaded_file check.
- Autosaves overwrite and insert logic was not visible.
- The block directory search handler and response shape were not provided.
- No database schema or tables were provided, so column-level data model requirements cannot be written.
- Only 600 of 4847 files were parsed. Are the remaining routes (including dynamic ones) in scope?
- Confirm that PostgreSQL replaces MySQL while the logical schema is kept.
- Which authentication mechanism (session, token or other) does the replacement auth layer use?
- Widgets: permissions_check, save_widget, retrieve_widgets, prepare_item_for_response and the non-force delete were not visible.
- Application passwords: the single-item delete and the preparation and schema methods were not visible.
- Attachments: the create, sideload, finalize, edit and post-process handlers and permission checks were not visible, including the finalize check against _wp_sideloaded_file.
- Autosaves: the overwrite and insert logic was not visible.
- Block directory: the search handler and response shape were not provided.
- What are the database tables and columns? None were provided.
- Are the 81 file-routed handlers beyond those in the dossier, including dynamic routes, in scope for this PRD?
- Confirm that PostgreSQL replaces MySQL while the logical schema is kept; no schema was provided.

## Business rules to verify post-cutover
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

### `AbstractApiBasedMode

## Integration contract
11 endpoint(s) documented, 0 WireMock stub(s) shipped under wiremock/mappings/, 1 external dependenc(ies). Full contract (including the data-migration section): docs/integration_contract.md in the job artifacts.

## Verification status
See bom.json (conformance gates, scans, approvals) next to this tree.

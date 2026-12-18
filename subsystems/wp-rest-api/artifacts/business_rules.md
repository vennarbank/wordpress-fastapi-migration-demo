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
- Deleting all passwords for a user propagates deletion errors; success returns `deleted: true` and the deletion count. [wp-includes/rest-api/endpoints/class-wp-rest-application-passwords-controller.php:392-411]

## Attachments

- Attachment batch processing is disabled. Sideload and finalize routes are registered only when client-side media processing is enabled. [wp-includes/rest-api/endpoints/class-wp-rest-attachments-controller.php:27-35] [wp-includes/rest-api/endpoints/class-wp-rest-attachments-controller.php:115-120] [wp-includes/rest-api/endpoints/class-wp-rest-attachments-controller.php:168-180]
- Post-processing requires an `action` equal to `create-image-subsizes`. [wp-includes/rest-api/endpoints/class-wp-rest-attachments-controller.php:82-103]
- Sideloading requires `image_size` as a non-empty string or non-empty array of non-empty strings, with each size name validated against currently registered sizes. `convert_format` defaults to true. [wp-includes/rest-api/endpoints/class-wp-rest-attachments-controller.php:129-166]
- Finalization accepts at most 100 sub-size entries, defaulting to an empty array; each entry’s `image_size` is validated against currently registered sizes. Optional width, height, and filesize must be positive integers; file and original-image names must be non-empty strings; MIME type must begin with `image/`. [wp-includes/rest-api/endpoints/class-wp-rest-attachments-controller.php:186-270]
- On create requests, `generate_sub_sizes` and `convert_format` default to true. An external image URL must pass URI schema validation and HTTP URL validation, limiting it to publicly reachable HTTP(S) URLs. [wp-includes/rest-api/endpoints/class-wp-rest-attachments-controller.php:291-341]

## Autosaves

### Routes and permissions
- The controller uses the parent post type’s registered REST and revisions controllers, falling back to `WP_REST_Posts_Controller` and `WP_REST_Revisions_Controller` when unavailable. The autosave route base is `autosaves`; the parent base uses `rest_base` or the post type name, and the namespace uses `rest_namespace` or `wp/v2`. [wp-includes/rest-api/endpoints/class-wp-rest-autosaves-controller.php:59-78]
- Collection and single-autosave readable routes, plus a creatable collection route, are registered. Parent and autosave identifiers are integer route parameters. [wp-includes/rest-api/endpoints/class-wp-rest-autosaves-controller.php:87-137]
- Reading autosaves requires the parent post to resolve successfully and the current user to have `edit_post` permission for it; otherwise the underlying error or an authorization error is returned. [wp-includes/rest-api/endpoints/class-wp-rest-autosaves-controller.php:161-176]
- Creating an autosave rejects an empty parent ID with a 404-style `rest_post_invalid_id` error, then delegates permission checking to the parent controller’s update permission check. [wp-includes/rest-api/endpoints/class-wp-rest-autosaves-controller.php:189-201]

### Creation and storage
- Unless core tests or autosave processing is already active, creation defines `DOING_AUTOSAVE`. [wp-includes/rest-api/endpoints/class-wp-rest-autosaves-controller.php:211-215]
- The parent post is resolved before preparation; failures are returned unchanged. The request is prepared through the parent controller, its ID is forced to the parent ID, and the current user ID is used for autosave decisions. [wp-includes/rest-api/endpoints/class-wp-rest-autosaves-controller.php:217-225]
- A post lock is checked before deciding whether the parent draft may be updated directly. A `draft` or `auto-draft` can be directly updated only when the current user is the post author and no post lock is active. [wp-includes/rest-api/endpoints/class-wp-rest-autosaves-controller.php:227-247]
- Directly updating an unlocked author-owned draft calls `wp_update_post()` with the prepared post converted to an array, slashed, and submitted for error reporting. [wp-includes/rest-api/endpoints/class-wp-rest-autosaves-controller.php:248-254]
- All other autosaves are stored through `create_post_autosave()`, including the request’s `meta` parameter. [wp-includes/rest-api/endpoints/class-wp-rest-autosaves-controller.php:254-256]
- Errors from saving are returned; successful results are loaded, forced into `edit` context, prepared for the response, and wrapped as a REST response. [wp-includes/rest-api/endpoints/class-wp-rest-autosaves-controller.php:258-268]
- Fetching a single autosave requires a positive parent ID; otherwise it returns a 404-style `rest_post_invalid_id` error. A missing autosave returns a 404-style `rest_post_no_autosave` error; an existing autosave is prepared for the response. [wp-includes/rest-api/endpoints/class-wp-rest-autosaves-controller.php:279-301]

### Collections and comparison
- Collection reads resolve the parent first and return that error if resolution fails. `HEAD` requests return an empty REST response without loading revisions. Other reads load all parent revisions with revision checking disabled, then include revisions whose post name contains `{parent ID}-autosave`. [wp-includes/rest-api/endpoints/class-wp-rest-autosaves-controller.php:314-335]
- The autosave schema is based on the revisions schema and adds a read-only, edit-context `preview_link` URI field. [wp-includes/rest-api/endpoints/class-wp-rest-autosaves-controller.php:346-363]
- `create_post_autosave()` resolves the supplied post ID and returns the post error if resolution fails. [wp-includes/rest-api/endpoints/class-wp-rest-autosaves-controller.php:378-385]
- An autosave is considered different when any shared revision field differs after whitespace normalization between the proposed data and the saved post. [wp-includes/rest-api/endpoints/class-wp-rest-autosaves-controller.php:387-395]
- Revisioned metadata is also compared when metadata is supplied; raw existing metadata is compared against the supplied value, defaulting a missing new value to an empty string. [wp-includes/rest-api/endpoints/class-wp-rest-autosaves-controller.php:398-411]
- Autosave ownership is user-specific: the current user ID is obtained, and the existing autosave is looked up for that post and user so it can be overwritten rather than creating multiple autosaves. [wp-includes/rest-api/endpoints/class-wp-rest-autosaves-controller.php:413-416]

## Block Directory

- The block-directory search endpoint is exposed under `wp/v2/block-directory/search`. [wp-includes/rest-api/endpoints/class-wp-rest-block-directory-controller.php:24-27, 34-47]
- Viewing the block directory requires both `install_plugins` and `activate_plugins`; failure of either capability returns an authorization error. [wp-includes/rest-api/endpoints/class-wp-rest-block-directory-controller.php:50-68]
- Searches the plugin directory using the request term, page size, and page number as `plugins_api('query_plugins')` parameters. Plugin-directory errors are augmented with HTTP status 500 and returned. [wp-includes/rest-api/endpoints/class-wp-rest-block-directory-controller.php:78-95]
- Search results with empty `blocks` data are discarded; remaining plugins are transformed and prepared for collection output. Only the first block in a plugin’s block list is mapped into the response. [wp-includes/rest-api/endpoints/class-wp-rest-block-directory-controller.php:97-109] [wp-includes/rest-api/endpoints/class-wp-rest-block-directory-controller.php:126-130]
- A block title uses the block-specific title when truthy, otherwise the plugin name. The plugin short description is trimmed to 30 words with `...`; the block ID is the plugin slug. [wp-includes/rest-api/endpoints/class-wp-rest-block-directory-controller.php:131-137]
- Plugin ratings and author block ratings are converted from a 100-point scale to a 5-point scale by dividing by 20. Rating counts and active-install counts are cast to integers; the author name is stripped of all HTML tags. [wp-includes/rest-api/endpoints/class-wp-rest-block-directory-controller.php:137-143]
- The icon uses the plugin’s `1x` icon when present, otherwise the literal `block-default`. `last_updated` is formatted as a GMT `Y-m-d\TH:i:s` timestamp, while `humanized_updated` uses a human-readable time difference followed by “ago.” [wp-includes/rest-api/endpoints/class-wp-rest-block-directory-controller.php:142-149]
- Links are added only when `_links` or `_embedded` is requested. Every result includes an install-plugin link containing the URL-encoded plugin slug. [wp-includes/rest-api/endpoints/class-wp-rest-block-directory-controller.php:152-175]
- If an installed plugin file is found for the slug, a second embeddable plugin link is added using the plugin file path without its final four characters. Installed-plugin lookup searches the directory matching the slug; no match returns an empty string, while a match uses the first plugin file returned. [wp-includes/rest-api/endpoints/class-wp-rest-block-directory-controller.php:178-208]
- The collection requires a nonempty string `term` with minimum length 1, defaults context to `view`, and removes the generic `search` parameter. Collection parameters remain filterable through `rest_block_directory_collection_params`. [wp-includes/rest-api/endpoints/class-wp-rest-block-directory-controller.php:307-328]

## Block Pattern Categories

- Registered block-pattern categories are exposed under the readable `wp/v2/block-patterns/categories` route. [wp-includes/rest-api/endpoints/class-wp-rest-block-pattern-categories-controller.php:24-47]
- Access is granted if the user can `edit_posts`, or if the user can edit posts for any post type enabled for REST exposure; otherwise an authorization error is returned. [wp-includes/rest-api/endpoints/class-wp-rest-block-pattern-categories-controller.php:49-73]
- `HEAD` requests return an empty REST response without retrieving categories. Other reads return every category registered in `WP_Block_Pattern_Categories_Registry`. [wp-includes/rest-api/endpoints/class-wp-rest-block-pattern-categories-controller.php:83-96]
- Category responses expose only `name`, `label`, and `description`, and only when the source value exists and the requested response fields include that key. Additional fields are added and the result is filtered according to the request context, defaulting to `view`. [wp-includes/rest-api/endpoints/class-wp-rest-block-pattern-categories-controller.php:108-122]
- Category schema fields are strings, read-only, and available in `view`, `edit`, and `embed` contexts. [wp-includes/rest-api/endpoints/class-wp-rest-block-pattern-categories-controller.php:137-165]

## Block Patterns

- The read-only `wp/v2/block-patterns/patterns` route is exposed. Reading patterns requires `edit_posts`, or the `edit_posts` capability of at least one REST-visible post type; otherwise an authorization error is returned. [wp-includes/rest-api/endpoints/class-wp-rest-block-patterns-controller.php:54-93]
- Remote core, featured, and current-theme patterns are loaded only once per controller instance before retrieving registered patterns. Every registered pattern is migrated, prepared, and converted into a collection response. [wp-includes/rest-api/endpoints/class-wp-rest-block-patterns-controller.php:104-121]
- The legacy categories `buttons`, `columns`, and `query` are replaced with `call-to-action`, `text`, and `posts`, respectively. Category migration is skipped when `categories` is absent or not an array; unmapped categories remain unchanged. [wp-includes/rest-api/endpoints/class-wp-rest-block-patterns-controller.php:27-37] [wp-includes/rest-api/endpoints/class-wp-rest-block-patterns-controller.php:135-151]
- Pattern content is parsed, nested pattern blocks are resolved, and the result is serialized before being returned. [wp-includes/rest-api/endpoints/class-wp-rest-block-patterns-controller.php:164-169]
- Responses include only fields selected by the request and available on the pattern; additional fields and context filtering are applied afterward. The default response context is `view`. [wp-includes/rest-api/endpoints/class-wp-rest-block-patterns-controller.php:171-196]
- Pattern response fields map REST names such as `viewportWidth`, `blockTypes`, `postTypes`, and `templateTypes` to their internal property names. [wp-includes/rest-api/endpoints/class-wp-rest-block-patterns-controller.php:171-185]
- Pattern schema fields are read-only and available in `view`, `edit`, and `embed` contexts. The `source` field is a string restricted to the enumerated core, plugin, theme, and pattern-directory sources. [wp-includes/rest-api/endpoints/class-wp-rest-block-patterns-controller.php:212-295]

## Block Renderer

- Readable and creatable access is registered for block names matching two lowercase hyphenated components separated by `/`. [wp-includes/rest-api/endpoints/class-wp-rest-block-renderer-controller.php:36-50]
- `attributes` defaults to an empty object. If the block is registered, attributes must validate against that block’s attribute schema, cannot contain additional properties, and are sanitized using the same schema. Attribute validation and sanitization are deferred for an unregistered block; the block is rejected later by the handler. [wp-includes/rest-api/endpoints/class-wp-rest-block-renderer-controller.php:51-89]
- When `post_id` is positive, the post must exist and the current user must have `edit_post` permission for it. Without a positive `post_id`, the current user must have `edit_posts`. [wp-includes/rest-api/endpoints/class-wp-rest-block-renderer-controller.php:111-140]
- A supplied positive `post_id` becomes the global post and is passed through `setup_postdata()` before rendering. [wp-includes/rest-api/endpoints/class-wp-rest-block-renderer-controller.php:153-163]
- The requested block must be registered and dynamic; missing or non-dynamic blocks return a 404 `block_invalid` error. [wp-includes/rest-api/endpoints/class-wp-rest-block-renderer-controller.php:165-175]
- Rendering simulates the structure produced by `parse_blocks`, using the requested block name, sanitized attributes, and empty inner-block/content arrays. Output is generated through `render_block()` and returned under `rendered`. [wp-includes/rest-api/endpoints/class-wp-rest-block-renderer-controller.php:178-194]
- The response schema requires a string `rendered` field and exposes it only in the `edit` context. [wp-includes/rest-api/endpoints/class-wp-rest-block-renderer-controller.php:209-223]

## Block Types

- Read-only collection, namespace-filtered collection, and individual block-type routes are provided under `wp/v2/block-types`. [wp-includes/rest-api/endpoints/class-wp-rest-block-types-controller.php:58-112]
- Collection and individual block-type reads require `edit_posts`, or an equivalent `edit_posts` capability for a REST-visible post type; failures return an authorization error. [wp-includes/rest-api/endpoints/class-wp-rest-block-types-controller.php:174-206]
- `HEAD` collection and item requests return an empty REST response without preparing response bodies. [wp-includes/rest-api/endpoints/class-wp-rest-block-types-controller.php:135-139] [wp-includes/rest-api/endpoints/class-wp-rest-block-types-controller.php:256-264]
- Collection results can be filtered by the requested namespace; only block types whose name begins with that namespace are included. [wp-includes/rest-api/endpoints/class-wp-rest-block-types-controller.php:141-161]
- Individual block-type lookup constructs the name as `namespace/name`; an unregistered block type returns a 404 `rest_block_type_invalid` error. [wp-includes/rest-api/endpoints/class-wp-rest-block-types-controller.php:174-185] [wp-includes/rest-api/endpoints/class-wp-rest-block-types-controller.php:216-223]
- Response fields are emitted only when included by the request. `attributes` comes from the block type’s attribute definitions, and `is_dynamic` comes from its dynamic-status check. [wp-includes/rest-api/endpoints/class-wp-rest-block-types-controller.php:266-275]
- Extra block-type properties are emitted only when requested, sourced from the object when present, otherwise from the schema default or an empty string. Deprecated script/style fields that are arrays are reduced to their first item; empty arrays become an empty string. Emitted fields are sanitized against their REST schema. [wp-includes/rest-api/endpoints/class-wp-rest-block-types-controller.php:277-330]
- Registered styles for the block are appended to schema-provided styles, then falsey style entries are removed. The default response context is `view`; additional fields and context filtering are applied before the REST response is created. [wp-includes/rest-api/endpoints/class-wp-rest-block-types-controller.php:334-357]
- `_links` and `_embedded` cause collection, self, and namespace-level `up` links to be added. Prepared block-type responses pass through the `rest_prepare_block_type` filter. [wp-includes/rest-api/endpoints/class-wp-rest-block-types-controller.php:359-397]

## Synced Patterns

- A synced pattern can be read only when the current user has `read_post` permission for the backing post; the parent post-read permission check must also succeed. [wp-includes/rest-api/endpoints/class-wp-rest-blocks-controller.php:22-37]
- Response filtering removes `title.rendered` and `content.rendered`, because synced patterns are not rendered independently of a post or page. These fields are also removed from the REST schema. [wp-includes/rest-api/endpoints/class-wp-rest-blocks-controller.php:39-59] [wp-includes/rest-api/endpoints/class-wp-rest-blocks-controller.php:89-98]
- The `wp_pattern_sync_status` meta value is promoted to a top-level response property, defaulting to an empty string when absent, and removed from the nested `meta` object. [wp-includes/rest-api/endpoints/class-wp-rest-blocks-controller.php:60-63]
- Pattern `title.raw` and `content.raw` are available in both `view` and `edit` contexts. [wp-includes/rest-api/endpoints/class-wp-rest-blocks-controller.php:78-87]

## Comments

### Routes, reactions, and permissions
- The controller serves comments under the `wp/v2/comments` REST base and initializes comment meta handling. Supported routes are collection read/create and single-comment read/update/delete; single-comment IDs must contain digits, and deletion supports a boolean `force` parameter defaulting to `false`. [wp-includes/rest-api/endpoints/class-wp-rest-comments-controller.php:60-65] [wp-includes/rest-api/endpoints/class-wp-rest-comments-controller.php:74-142]
- Note reactions accept exactly seven lowercase hexadecimal emoji keys: thumbs up, plus, heart, celebration, smile, eyes, and rocket. [wp-includes/rest-api/endpoints/class-wp-rest-comments-controller.php:38-53]
- Reading comments associated with a post requires permission to read that post; reading comments with no post (`post_id` zero) requires `moderate_comments`. [wp-includes/rest-api/endpoints/class-wp-rest-comments-controller.php:159-175]
- For `note` or `reaction` queries on post types that do not support notes, users who can edit the post receive a 403-style unsupported-post-type error. [wp-includes/rest-api/endpoints/class-wp-rest-comments-controller.php:153-155] [wp-includes/rest-api/endpoints/class-wp-rest-comments-controller.php:177-183]
- For users unable to edit an unsupported post type, `status` must equal `array('approve')`, `type` must equal `'comment'`, and `author`, `author_exclude`, and `author_email` must be empty. [wp-includes/rest-api/endpoints/class-wp-rest-comments-controller.php:186-204]
- In `edit` context, requesting notes for specific posts requires `edit_post` capability for every requested post. Without a post filter, users must have `moderate_comments`. Users without `edit_posts` are subject to the same protected-parameter restrictions; forbidden parameters produce an authorization-required error. [wp-includes/rest-api/endpoints/class-wp-rest-comments-controller.php:209-251]

### Query preparation
- Collection query parameters are mapped to the corresponding `WP_Comment_Query` arguments only when registered and present in the request. [wp-includes/rest-api/endpoints/class-wp-rest-comments-controller.php:266-301]
- `author_email` and `search` default to empty strings when absent. The `orderby` value is normalized before being passed to the query. [wp-includes/rest-api/endpoints/class-wp-rest-comments-controller.php:304-313]
- Comment queries disable `no_found_rows`, enable comment-post-cache updates, and always initialize an empty date query. `before` and `after` request values are placed into the first date-query clause. [wp-includes/rest-api/endpoints/class-wp-rest-comments-controller.php:315-329]
- When no explicit offset is supplied, pagination computes the offset as `per_page * (absint(page) - 1)`. [wp-includes/rest-api/endpoints/class-wp-rest-comments-controller.php:331-333]
- `HEAD` requests query only comment IDs and disable comment-meta-cache priming. [wp-includes/rest-api/endpoints/class-wp-rest-comments-controller.php:335-341]
- A `rest_comment_query` filter can modify the prepared comment-query arguments before execution. [wp-includes/rest-api/endpoints/class-wp-rest-comments-controller.php:343-356]
- Non-`HEAD` note listings may prefetch reaction summaries in an aggregated query to avoid per-item N+1 queries. [wp-includes/rest-api/endpoints/class-wp-rest-comments-controller.php:359-364]

## Base REST Controller

- The base controller stores a route namespace, route base, and cached schema; subclasses are expected to provide route registration. [wp-includes/rest-api/endpoints/class-wp-rest-controller.php:15-55]
- The default collection/item CRUD methods, permission checks, database preparation, and response preparation are intentionally unavailable and return `WP_Error` with code `invalid-method` and HTTP status 405. [wp-includes/rest-api/endpoints/class-wp-rest-controller.php:58-260]
- When preparing a response for a collection, non-`WP_REST_Response` values are returned unchanged. For `WP_REST_Response` values, response data is converted to an array and compact response links are added under `_links` when present. [wp-includes/rest-api/endpoints/class-wp-rest-controller.php:263-284]
- Response fields are filtered according to the item schema and requested context. [wp-includes/rest-api/endpoints/class-wp-rest-controller.php:287-301]
- The public schema removes `arg_options` from every property while retaining the rest of the schema. [wp-includes/rest-api/endpoints/class-wp-rest-controller.php:314-332]
- Collection pagination defaults to page `1` and `10` items per page; page and per-page values are sanitized with `absint`, page has a minimum of `1`, and per-page is constrained to `1` through `100`. [wp-includes/rest-api/endpoints/class-wp-rest-controller.php:334-360]
- Search parameters are strings sanitized with `sanitize_text_field`. [wp-includes/rest-api/endpoints/class-wp-rest-controller.php:361-367]
- The context parameter is a sanitized key validated as a REST argument; when schema properties define contexts, its enum is the unique set of those contexts sorted in reverse order. [wp-includes/rest-api/endpoints/class-wp-rest-controller.php:370-407]

## Site Export

- The site-export endpoint is registered at `wp-block-editor/v1/export` and supports readable requests only. [wp-includes/rest-api/endpoints/class-wp-rest-edit-site-export-controller.php:24-45]
- Export permission requires the current user to have the `export` capability; otherwise the endpoint returns an authorization-required error. [wp-includes/rest-api/endpoints/class-wp-rest-edit-site-export-controller.php:48-65]
- Export generation delegates to `wp_generate_block_templates_export_file()`. If export generation fails, the returned error is assigned HTTP status 500. [wp-includes/rest-api/endpoints/class-wp-rest-edit-site-export-controller.php:67-83]
- Successful exports are sent as ZIP attachments named from the stylesheet basename, with content length taken from the generated file. After streaming the export, the temporary file is deleted and execution terminates. [wp-includes/rest-api/endpoints/class-wp-rest-edit-site-export-controller.php:85-93]
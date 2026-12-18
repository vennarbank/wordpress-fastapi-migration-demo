# Overview

This project replaces the legacy PHP REST API with a clean Python 3.11 service using FastAPI and PostgreSQL. The target service shall implement the core WordPress domain entities—posts, pages, users, comments, categories, tags, media, widgets, and options—and expose `/wp-json/wp/v2/*`-compatible routes plus `/health`.

The repository analysis found 63 PHP files, eight PHP file-routed handlers, no detected build tools, no detected dependencies, no detected database driver, no detected database calls, and no detected schema file. The eight handlers shall be ported to FastAPI routing; their exact paths, methods, parameters, namespaces, and dynamic route matching shall be verified from source.

PostgreSQL shall be the exclusive target database and system of record. SQLAlchemy with `psycopg` or `asyncpg` shall provide database access. Authentication shall use JWT Bearer tokens with PyJWT/passlib and role-based access control backed by PostgreSQL users, roles, and capabilities. This replaces legacy WordPress cookie/nonce authentication.

The documented WordPress REST business rules are compatibility requirements. Their cited WordPress controller paths are evidence for the rules in the business-rule dossier, not claims that those files were present in the analyzed repository.

# Functional Requirements

## FR1. Service, routes, and controller compatibility

1. The service shall run on Python 3.11 with FastAPI.
2. The service shall expose `/health`.
3. The service shall expose `/wp-json/wp/v2/*`-compatible routes for posts, pages, users, comments, categories, tags, media, widgets, and options.
4. The eight legacy PHP file-routed handlers shall be ported to FastAPI routing. Their exact paths, methods, parameters, namespaces, and dynamic route matching shall be verified from source rather than inferred from the handler count.
5. Controllers shall retain route namespace, route base, and cached-schema concepts where required by documented compatibility behavior.
6. Unsupported default controller operations shall return `invalid-method` with HTTP 405.
7. Collection response preparation shall leave non-response values unchanged. For response objects, response data shall be converted to an array and compact response links shall be added under `_links` when present.

## FR2. Authentication and authorization

1. The service shall accept JWT Bearer authentication, using PyJWT for JWT operations and passlib for password-related authentication operations.
2. Role-based access control shall use PostgreSQL-backed users, roles, and capabilities.
3. Capability checks shall support at least `read`, `edit_posts`, `edit_post`, `read_post`, `moderate_comments`, `list_app_passwords`, `read_app_password`, `create_app_password`, `edit_app_password`, `delete_app_passwords`, `install_plugins`, and `activate_plugins`.
4. Application-password operations shall resolve the target user before capability evaluation and propagate target-user resolution errors.

## FR3. Widgets

1. Widget collection and individual reads shall allow access when the requested sidebar—or any sidebar in a collection—has `show_in_rest` enabled; otherwise the general controller permission check shall apply.
2. Collections shall support sidebar filtering and omit inaccessible sidebars when the general permission check fails. `HEAD` collection requests shall return an empty body.
3. Reading a widget without a sidebar shall return 404.
4. Creation shall save the widget before assigning it to the requested sidebar. Save errors shall stop processing. Successful creation shall use edit context and return HTTP 201.
5. Updates shall refresh sidebar and widget state before processing. An unassigned registered `WP_Widget` shall return 404; an unassigned non-`WP_Widget` may proceed without a sidebar.
6. Widget data shall be saved only when `instance` or `form_data` is present. A supplied sidebar that differs from the current sidebar shall reassign the widget. Update responses shall use edit context.
7. Deletion shall require sidebar membership or return 404, use edit context, and branch on `force`. When `force` is true, the flow shall prepare the response and deletion form data before firing the `delete_widget` action.

## FR4. Abilities

### Categories and listing

1. Category slugs shall contain lowercase alphanumeric segments separated by single hyphens. Category collection and individual reads shall require the `read` capability.
2. Category collections shall default to page 1 and 50 items. Page shall have a minimum of 1; per-page values shall range from 1 through 100. Pages beyond the last page shall return no items.
3. Paginated category responses shall include total and total-page headers, a previous link when the page exceeds 1, and a next link when the page is below the maximum. `HEAD` requests shall return an empty body while retaining pagination headers and applicable links. Missing categories shall return 404.
4. Ability names shall contain only letters, digits, hyphens, or slashes. Ability collection reads shall require the `read` capability.
5. Ability collection queries shall require `show_in_rest=true`; caller-supplied metadata shall be merged first and shall not override that requirement. Optional non-empty category, namespace, and required-capabilities filters shall be applied.
6. Ability collections shall use the category pagination defaults, limits, out-of-range behavior, headers, links, and `HEAD` behavior. A missing or non-REST-visible ability shall return 404.

### Execution

7. Execution names shall match letters, digits, hyphens, and slashes. A nonexistent ability shall return 404. An ability must exist and have `show_in_rest` enabled to pass the REST permission check.
8. Read-only abilities shall accept GET only. Abilities marked both destructive and idempotent shall accept PUT or DELETE; all others shall accept POST. Invalid methods shall return 405.
9. POST and PUT shall reject `input` in the query string. DELETE shall reject `input` in JSON or form data. GET and DELETE shall read input from the query; other methods shall read JSON first and then form data.
10. Input preparation shall occur before the permission check. Preparation errors shall default to HTTP 400 only when no status is already set. Permission errors and false permission results shall use the authorization-required status.
11. Ability errors shall propagate. Successful results shall be prepared using the ability output schema, preserving empty objects for JSON encoding.

## FR5. Application passwords

1. Listing, reading, creating, editing, and deleting application passwords shall require, respectively, `list_app_passwords`, `read_app_password`, `create_app_password`, `edit_app_password`, and `delete_app_passwords`. Each operation shall resolve the target user first and propagate resolution errors.
2. Creation shall prepare request data before storage. Successful creation shall return the generated chunked password in edit context, use HTTP 201, and include a `Location` header.
3. Updating shall resolve the existing password, prepare request data, and propagate resolution, preparation, or save errors. Successful updates shall fire the post-insert action with `creating=false` and return edit-context data.
4. Deleting all passwords for a user shall propagate deletion errors. Successful deletion shall return `deleted: true` and the deletion count.

## FR6. Attachments and media

1. Attachment batch processing shall be disabled. Sideload and finalize routes shall be registered only when client-side media processing is enabled.
2. Post-processing shall require `action=create-image-subsizes`.
3. Sideloading shall require `image_size` to be a non-empty string or a non-empty array of non-empty strings. Each requested size shall be validated against registered sizes. `convert_format` shall default to true.
4. Finalization shall accept at most 100 sub-size entries and default to an empty array. Each entry’s image size shall be validated against registered sizes. Optional width, height, and filesize values shall be positive integers; file and original-image names shall be non-empty strings; MIME types shall begin with `image/`.
5. Create requests shall default `generate_sub_sizes` and `convert_format` to true. External image URLs shall pass URI-schema and HTTP-URL validation and be limited to publicly reachable HTTP(S) URLs.

## FR7. Autosaves

1. Autosave routes shall use the parent post type’s registered REST and revisions controllers, falling back to the standard post and revisions controllers when unavailable. The autosave route base shall be `autosaves`; the parent route base shall use `rest_base` or the post type name; the namespace shall use `rest_namespace` or `wp/v2`.
2. Collection and single-autosave read routes, plus a creatable collection route, shall be available. Parent and autosave identifiers shall be integers.
3. Reads shall resolve the parent and require `edit_post`; underlying parent-resolution errors shall be returned. An empty parent ID during creation shall return a 404-style `rest_post_invalid_id` error. Creation permission shall delegate to the parent controller’s update permission check.
4. Unless core tests or autosave processing is already active, creation shall define `DOING_AUTOSAVE`. Creation shall resolve the parent before preparation, use parent-controller preparation, force the prepared ID to the parent ID, and use the current user ID for autosave decisions.
5. A post lock shall be checked before deciding whether a draft may be updated directly. An unlocked `draft` or `auto-draft` owned by the current user may be updated directly, passing the prepared post as a slashed array with error reporting enabled.
6. Other autosaves shall be stored through autosave creation, including request `meta`. Save errors shall be returned unchanged. Successful autosaves shall be loaded, prepared in edit context, and wrapped as REST responses.
7. Single-autosave reads shall require a positive parent ID. A missing autosave shall return a 404-style `rest_post_no_autosave` error.
8. Collection reads shall resolve the parent and return parent errors unchanged. `HEAD` collection requests shall return an empty body without loading revisions. Other reads shall include revisions whose post name contains `{parent ID}-autosave`.
9. The schema shall be based on the revisions schema and add a read-only, edit-context `preview_link` URI field.
10. An autosave shall be considered different when shared revision fields differ after whitespace normalization. Supplied revisioned metadata shall also be compared, treating missing new metadata as an empty string.
11. Autosaves shall be owned per user and overwrite an existing autosave for the same post and user.

## FR8. Block directory, pattern categories, and patterns

1. Block-directory search shall be exposed at `wp/v2/block-directory/search`. Access shall require both `install_plugins` and `activate_plugins`.
2. Search shall pass term, page size, and page number to the plugin-directory query. Plugin-directory errors shall be returned with HTTP status 500. Results with empty block data shall be discarded; only the first block in each plugin’s block list shall be mapped.
3. A block title shall use the block-specific title when truthy and otherwise the plugin name. Plugin descriptions shall be trimmed to 30 words with `...`; block IDs shall use plugin slugs.
4. Ratings shall be divided by 20; rating counts and active-install counts shall be integers. Author names shall have HTML tags removed. The icon shall use the plugin’s `1x` icon or `block-default`. `last_updated` shall use GMT `Y-m-d\TH:i:s`; `humanized_updated` shall use a human-readable time difference followed by “ago.”
5. Links shall be added only when `_links` or `_embedded` is requested. Every result shall include an install-plugin link containing the URL-encoded plugin slug. A matching installed plugin shall receive a second embeddable link using the plugin file path without its final four characters.
6. Search shall require a non-empty `term`, default context to `view`, remove generic `search`, and preserve collection-parameter filtering.
7. Registered pattern categories shall be readable at `wp/v2/block-patterns/categories`. Access shall require `edit_posts` or equivalent permission for at least one REST-visible post type. `HEAD` requests shall return an empty body; other reads shall return all registered categories.
8. Category responses shall expose only available and requested `name`, `label`, and `description` fields. Additional fields shall be handled and responses filtered according to context, defaulting to `view`. Category fields shall be read-only strings available in `view`, `edit`, and `embed`.
9. Read-only patterns shall be exposed at `wp/v2/block-patterns/patterns`. Access shall use the same `edit_posts` or REST-visible-post-type permission rule.
10. Remote core, featured, and current-theme patterns shall load once per controller instance.
11. Categories `buttons`, `columns`, and `query` shall map to `call-to-action`, `text`, and `posts`. Category migration shall be skipped when `categories` is absent or not an array; unmapped categories shall remain unchanged.
12. Pattern content shall be parsed, nested patterns resolved, and serialized. Responses shall include only requested and available fields and shall apply context filtering, defaulting to `view`.
13. REST names `viewportWidth`, `blockTypes`, `postTypes`, and `templateTypes` shall map to internal properties. Pattern fields shall be read-only in `view`, `edit`, and `embed`. `source` shall use the documented core, plugin, theme, and pattern-directory enumeration.

## FR9. Block rendering, block types, and synced patterns

1. Block renderer access shall be registered for names matching two lowercase hyphenated components separated by `/`. `attributes` shall default to an empty object.
2. Registered-block attributes shall validate against the block schema, reject additional properties, and be sanitized. Validation and sanitization shall be deferred for an unregistered block until the handler rejects it.
3. A positive `post_id` shall require an existing post and `edit_post`; without one, the caller shall require `edit_posts`. A supplied positive post shall become the global post and be passed through post-data setup.
4. Missing or non-dynamic blocks shall return a 404 `block_invalid` error. Rendering shall use the requested block name, sanitized attributes, and empty inner-block and content arrays.
5. Rendering shall return a required string `rendered` field available only in edit context.
6. Read-only, namespace-filtered, and individual block-type routes shall be provided under `wp/v2/block-types`. Block-type reads shall require `edit_posts` or equivalent permission for a REST-visible post type. Collection and item `HEAD` requests shall return empty bodies.
7. Namespace filtering shall include only names beginning with the requested namespace. Individual lookup shall construct `namespace/name`; missing types shall return `rest_block_type_invalid` with 404.
8. Fields shall be emitted only when requested. `attributes` and `is_dynamic` shall come from the registered block type.
9. Extra properties shall use object values, schema defaults, or empty strings. Deprecated script/style arrays shall reduce to their first item; empty arrays shall become an empty string. Emitted fields shall be sanitized against the REST schema.
10. Registered styles shall be appended to schema-provided styles and falsey entries removed. Context shall default to `view`.
11. `_links` or `_embedded` shall add collection, self, and namespace-level `up` links. Prepared block-type responses shall pass through the block-type preparation filter.
12. Synced-pattern reads shall require `read_post` for the backing post and a successful parent post-read permission check.
13. Synced-pattern responses and schemas shall remove `title.rendered` and `content.rendered`. `wp_pattern_sync_status` shall be promoted to a top-level property, defaulting to an empty string, and removed from nested metadata. Pattern `title.raw` and `content.raw` shall be available in both `view` and `edit`.

## FR10. Comments and reactions

1. Comments shall use the `wp/v2/comments` REST base and initialize comment meta handling. Collection read/create and single-comment read/update/delete routes shall be available. Single-comment IDs shall contain digits. Deletion shall support boolean `force`, defaulting to `false`.
2. Note reactions shall accept exactly seven lowercase hexadecimal emoji keys: thumbs up, plus, heart, celebration, smile, eyes, and rocket.
3. Reading comments associated with a post shall require permission to read that post. Reading comments with `post_id=0` shall require `moderate_comments`.
4. For note or reaction queries on post types that do not support notes, users who can edit the post shall receive a 403-style unsupported-post-type error. Other users shall be restricted to `status=array('approve')`, `type='comment'`, and empty `author`, `author_exclude`, and `author_email`.
5. In edit context, notes for specified posts shall require `edit_post` for every post. Without a post filter, edit-context note requests shall require `moderate_comments`. Users without `edit_posts` shall be subject to the protected-parameter restrictions; forbidden parameters shall return an authorization-required error.
6. Registered and present collection parameters shall map to comment-query arguments. Missing `author_email` and `search` shall default to empty strings. `orderby` shall be normalized before query execution.
7. Queries shall disable found-row counting, enable comment-post-cache updates, and initialize an empty date query. `before` and `after` shall populate the first date-query clause.
8. Without an explicit offset, pagination shall calculate `per_page * (absint(page) - 1)`.
9. `HEAD` requests shall query only comment IDs and disable comment-meta-cache priming. A comment-query filter shall be able to modify prepared query arguments.
10. Non-`HEAD` note listings may prefetch aggregated reaction summaries to avoid per-item N+1 queries.

# Non-Functional Requirements

1. **Compatibility:** Preserve documented route, method, status, validation, permission, response-context, header, link, and error behavior.
2. **Security:** Use parameterized queries exclusively and validate external input at trust boundaries.
3. **Authentication:** Use JWT Bearer authentication with PyJWT/passlib and role-based access control.
4. **Database:** Use PostgreSQL exclusively through SQLAlchemy with `psycopg` or `asyncpg`.
5. **Integrity:** Mutation failures shall not be reported as successful operations.
6. **HTTP semantics:** `HEAD` responses shall retain required headers and links while returning empty bodies.
7. **Privacy:** Do not expose credentials or unnecessarily reproduce the scanned email address.
8. **Verification:** Compatibility tests shall cover documented business rules and verified legacy route behavior.
9. **Evidence discipline:** WordPress controller citations shall be treated as compatibility-rule evidence only and shall not be represented as verified legacy-repository files unless independently confirmed.

# Data Model

The target PostgreSQL model shall support:

- posts and pages;
- users, roles, and capabilities;
- comments and reaction data;
- categories and tags;
- media and attachment-processing metadata;
- widgets and sidebars;
- options;
- application passwords;
- autosaves;
- abilities and ability categories;
- block types, patterns, and synced-pattern metadata.

The analysis detected no legacy database driver, database call, or schema file. Legacy table names, identifiers, keys, retention rules, and exact migration mappings are therefore not established. Target relationships describe required target-domain relationships, not a copied legacy schema.

```mermaid
erDiagram
    USER ||--o{ POST : authors
    USER ||--o{ COMMENT : authors
    USER ||--o{ AUTOSAVE : owns
    USER ||--o{ APPLICATION_PASSWORD : owns
    POST ||--o{ COMMENT : receives
    POST ||--o{ AUTOSAVE : has
    SIDEBAR ||--o{ WIDGET : contains
    POST }o--o{ CATEGORY : classified_as
    POST }o--o{ TAG : labeled_with
```

Foreign keys, uniqueness constraints, retention rules, and legacy-to-target mappings shall be finalized where the documented behavior does not define them.

# Migration Constraints

1. **`PHP (63)`** shall be replaced by Python 3.11 with FastAPI.
2. **`Authentication`** shall be replaced by JWT Bearer authentication using PyJWT/passlib and role-based access control.
3. PostgreSQL shall be the exclusive target database and system of record. SQLAlchemy with `psycopg` or `asyncpg` shall provide database access.
4. The eight legacy PHP file-routed handlers shall be ported; their exact paths, methods, namespaces, parameters, and dynamic matching shall be confirmed from source.
5. No legacy schema or persistence mapping shall be inferred from the analysis, which detected no database driver, database call, or schema file.
6. No build tools or dependencies were detected in the legacy application; target dependencies shall be limited to those required by the resolved design.
7. Public API signatures and documented externally observable behavior shall remain stable.
8. Attachment batch processing shall not be added.
9. Documented capability checks, errors, response contexts, headers, links, and conditional route behavior shall be preserved.
10. All database access shall use parameterized queries.
11. PostgreSQL-backed users, roles, and capabilities shall provide the target identity and capability model.
12. WordPress core-file references shall be used as compatibility-rule evidence only, unless independently verified in the analyzed repository.
13. The exact legacy route definitions remain a source-verification task and are not inferred from the eight-handler count.
14. The clean target service, PostgreSQL system of record, JWT authentication, and PostgreSQL-backed identity and capability provider are resolved design decisions, not open questions.

# Open Questions

1. **What are the exact paths, methods, namespaces, and parameter schemas for each of the eight legacy handlers?**  
   Blocking: false  
   Needs: Legacy API owner and route-by-route source inspection.

2. **Which registered post types, sidebars, widgets, abilities, image sizes, blocks, patterns, and plugin-directory integrations will be available in the target runtime?**  
   Blocking: false  
   Needs: Product owner and integration owner.

3. **What deployment, hosting, PostgreSQL version, and connection-pooling requirements apply?**  
   Blocking: false  
   Needs: Infrastructure owner.

4. **What privacy, retention, and deletion requirements apply to emails, comments, application passwords, and attachment metadata?**  
   Blocking: false  
   Needs: Privacy officer and security owner.

5. **Which client fixtures and expected payloads should be used for compatibility verification?**  
   Blocking: false  
   Needs: API consumers and test owner.

```prd-envelope
{"acceptance_criteria":[{"criterion":"The target service runs on Python 3.11 with FastAPI and exposes /health and /wp-json/wp/v2/*-compatible routes for the required WordPress domain entities.","evidence":["operator","context:Target","matrix:PHP (63)","matrix:8 route handlers"]},{"criterion":"PHP (63) is replaced by Python 3.11 with FastAPI.","evidence":["matrix:PHP (63)","operator"]},{"criterion":"Authentication is replaced by JWT Bearer authentication using PyJWT/passlib and role-based access control backed by PostgreSQL users, roles, and capabilities.","evidence":["matrix:Authentication","operator correction:Authentication"]},{"criterion":"The eight legacy file-routed handlers are ported to FastAPI routing, with exact route definitions verified from the legacy source rather than fabricated.","evidence":["matrix:8 route handlers","context:Route handlers","operator correction:Citations"]},{"criterion":"Unsupported base-controller operations return invalid-method with HTTP 405, and collection response preparation follows the documented response behavior.","evidence":["business-rule dossier:Base REST Controller"]},{"criterion":"Widget reads and mutations preserve the documented sidebar access, save ordering, status, edit context, reassignment, and deletion behavior.","evidence":["business-rule dossier:Widgets"]},{"criterion":"Ability categories and listings enforce documented validation, capability, filtering, pagination, HEAD, and 404 behavior.","evidence":["business-rule dossier:Abilities"]},{"criterion":"Ability execution preserves method selection, input-source restrictions, preparation order, authorization errors, and output-schema handling.","evidence":["business-rule dossier:Ability execution"]},{"criterion":"Application-password operations enforce documented capabilities and preserve target-user resolution, response, status, header, and deletion behavior.","evidence":["business-rule dossier:Application Passwords"]},{"criterion":"Attachment processing preserves documented route enablement and action, image-size, metadata, MIME, count, and public-URL validation.","evidence":["business-rule dossier:Attachments"]},{"criterion":"Autosave routes preserve documented routing, permissions, DOING_AUTOSAVE condition, storage decisions, comparisons, ownership, schemas, and errors.","evidence":["business-rule dossier:Autosaves"]},{"criterion":"Block-directory, pattern-category, and pattern routes preserve documented permissions, transformations, filtering, migration, serialization, and link behavior.","evidence":["business-rule dossier:Block Directory and Patterns"]},{"criterion":"Block rendering, block types, and synced patterns preserve documented validation, permission, error, field, link, and metadata behavior.","evidence":["business-rule dossier:Block Renderer, Block Types, and Synced Patterns"]},{"criterion":"Comment routes preserve documented permissions, reactions, query preparation, pagination, HEAD, and reaction-summary behavior.","evidence":["business-rule dossier:Comments"]},{"criterion":"The target uses PostgreSQL exclusively through SQLAlchemy with psycopg or asyncpg and does not infer an undocumented legacy schema.","evidence":["matrix:Database","operator correction:Database"]},{"criterion":"Database access uses parameterized queries, trust-boundary inputs are validated, and failed mutations are not reported as successful.","evidence":["operator instructions","Non-Functional Requirements"]},{"criterion":"WordPress controller references are treated as compatibility-rule evidence only and are not represented as verified legacy-repository files unless independently confirmed.","evidence":["operator correction:Citations","Migration Constraints"]}],"open_questions":[{"question":"What are the exact paths, methods, namespaces, and parameter schemas for each of the eight legacy handlers?","blocking":false,"needs":"Legacy API owner and route-by-route source inspection."},{"question":"Which registered post types, sidebars, widgets, abilities, image sizes, blocks, patterns, and plugin-directory integrations will be available in the target runtime?","blocking":false,"needs":"Product owner and integration owner."},{"question":"What deployment, hosting, PostgreSQL version, and connection-pooling requirements apply?","blocking":false,"needs":"Infrastructure owner."},{"question":"What privacy, retention, and deletion requirements apply to emails, comments, application passwords, and attachment metadata?","blocking":false,"needs":"Privacy officer and security owner."},{"question":"Which client fixtures and expected payloads should be used for compatibility verification?","blocking":false,"needs":"API consumers and test owner."}]}
```

## Tracked open questions

Answer at this gate with one line per question: `Q<n>: <answer>`. Only an explicit answer closes a question.

| ID | Question | Blocking | Status | Answer |
|---|---|---|---|---|
| Q1 | What authentication mechanism replaces the legacy authentication layer? | yes | open |  |
| Q2 | What does the blank Auth target represent, and which identity and capability provider should FastAPI use? | yes | open |  |
| Q3 | What are the exact paths, methods, namespaces, and parameter schemas for the eight route handlers? | yes | open |  |
| Q4 | Which legacy data source supplies the implied persistent entities? | yes | open |  |
| Q5 | Does PostgreSQL become the system of record for all implied entities? | yes | open |  |
| Q6 | What are the legacy identifiers, uniqueness rules, foreign keys, and retention rules? | yes | open |  |
| Q7 | Which registered runtime objects and integrations must exist in the target environment? | yes | open |  |
| Q8 | What compatibility-test fixtures and expected payloads are required? | yes | open |  |
| Q9 | Should remote plugin-directory and media operations be synchronous, queued, or disabled? | yes | open |  |
| Q10 | What are the deployment and PostgreSQL infrastructure requirements? | yes | open |  |
| Q11 | Which clients depend on exact headers, links, contexts, or error payloads? | no | open |  |
| Q12 | What privacy, retention, and deletion requirements apply to passwords, emails, comments, and attachment metadata? | yes | open |  |
| Q13 | What observability and audit events are required? | no | open |  |
| Q14 | What are the exact paths, methods, and parameter schemas for each of the eight legacy handlers, and how do they map to the target routes? | no | open |  |
| Q15 | What are the existing source-of-truth systems, identifiers, keys, and retention rules for legacy data that must be migrated into PostgreSQL? | no | open |  |
| Q16 | Which registered post types, sidebars, widgets, abilities, image sizes, blocks, patterns, and plugin-directory integrations must be present in the target environment? | no | open |  |
| Q17 | What deployment, hosting, PostgreSQL version, and connection-pooling requirements apply? | no | open |  |
| Q18 | What privacy, retention, and deletion requirements apply to emails, comments, and attachment metadata? | no | open |  |
| Q19 | What are the exact paths, methods, namespaces, and parameter schemas for each of the eight legacy handlers? | no | open |  |
| Q20 | Which registered post types, sidebars, widgets, abilities, image sizes, blocks, patterns, and plugin-directory integrations will be available in the target runtime? | no | open |  |
| Q21 | What privacy, retention, and deletion requirements apply to emails, comments, application passwords, and attachment metadata? | no | open |  |
| Q22 | Which client fixtures and expected payloads should be used for compatibility verification? | no | open |  |


## Goal quality (advisory)
An unattended run holds at this gate while evidence or threshold is missing.
- threshold: no criterion states a pass/fail line (a number, 'all', 'zero', 'within')
- scope: nothing names what is out of scope

## 🐟 EGM Goldfish Review

EGM Goldfish Review: CHANGES REQUESTED
Blocking findings: 22, Advisory findings: 13

Blocking Issues:
- [egm-design] [BLOCKING] The spec commits to replacing legacy authentication with JWT but provides no migration, token issuance/rotati
- [egm-design] [BLOCKING] The target promises broad WordPress REST compatibility, including widgets, abilities, autosaves, blocks, and 
- [egm-design] [BLOCKING] PostgreSQL is declared the exclusive system of record, but legacy data sources, mappings, migration strategy,
- [egm-design] [BLOCKING] Security-sensitive behavior is underspecified: JWT claims and lifetimes, password hashing parameters, secret 
- [egm-design] [BLOCKING] Attachment URL validation requires publicly reachable HTTP(S) URLs but does not specify defenses against DNS 
- [egm-design] [BLOCKING] Application-password operations are included, but their credential storage, display-once behavior, hashing, r
- [egm-design] [ADVISORY] The spec allows either `psycopg` or `asyncpg` and synchronous or asynchronous SQLAlchemy usage without select
- [egm-implementation-readiness] [BLOCKING] The eight legacy routes are not specified: paths, HTTP methods, parameters, namespaces, authentication behavi
- [egm-implementation-readiness] [BLOCKING] The PostgreSQL schema is not actionable. Tables, columns, types, foreign keys, uniqueness constraints, indexe
- [egm-implementation-readiness] [BLOCKING] The specification permits mutually different database-access implementations—SQLAlchemy with `psycopg` or `as

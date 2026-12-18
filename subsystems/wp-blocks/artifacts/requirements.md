# Overview

Build a clean REST API service using Python 3.11, FastAPI, and PostgreSQL.

The service will implement the core WordPress domain entities:

- Posts
- Pages
- Users
- Comments
- Categories
- Tags
- Media
- Widgets
- Options

Expose `/wp-json/wp/v2/*`-compatible routes for those entities and `GET /health`.

Replace legacy WordPress cookie/nonce authentication with JWT Bearer authentication using PyJWT and passlib, together with role-based access control.

The analysis identified 869 walked files, 118 parsed PHP files, no detected build tools, zero detected dependencies, and eight PHP file-routed handlers. The ingest scan detected no PII and no credential-shaped strings. These aggregate analysis results do not establish individual legacy route contracts or runtime features.

The target API contract is defined by this PRD and the finalized WordPress-compatible route contract.

The supplied block rules remain requirements for the block-rendering boundary. They do not create additional REST endpoints.

# Functional Requirements

## Service and API

### FR-1 — Health endpoint

The service shall expose `GET /health` and return a successful health response when the API service is available.

### FR-2 — WordPress-compatible resources

The service shall expose `/wp-json/wp/v2/*`-compatible REST routes for:

- Posts
- Pages
- Users
- Comments
- Categories
- Tags
- Media
- Widgets
- Options

The routes shall use PostgreSQL-backed persistence.

### FR-3 — Scope of detected handlers

The service shall not infer additional target routes, request schemas, response schemas, or dynamic route patterns from the reported eight PHP file-routed handlers. The eight-handler count is an analysis result, not an individual route contract.

## Authentication and authorization

### FR-4 — JWT authentication

The service shall replace legacy WordPress cookie/nonce authentication with JWT Bearer authentication using PyJWT and passlib.

Authenticated requests shall provide a Bearer token, and the service shall reject missing or invalid authentication for operations requiring authentication.

### FR-5 — Role-based access control

The service shall apply role-based access control to protected operations using the authenticated identity and its assigned role or capabilities.

The `edit_theme_options` capability shall be used for the widget-preview authorization rule described below. Operation-specific permissions not defined by the supplied material shall follow the finalized API and security contract.

### FR-6 — Widget preview authorization

A widget preview request shall do nothing unless:

1. Its query parameter is non-empty; and
2. The authenticated user can `edit_theme_options`.

For an authorized request with a non-empty parameter, the renderer shall define `IFRAME_REQUEST`, render the registered legacy-widget block identified by the parameter, and exit.

## Legacy widget behavior

### FR-7 — Widget selection

If `id` is present, the renderer shall render that widget using its discovered sidebar and return immediately.

If `id` is absent and `idBase` is missing, or the widget key or widget object is unavailable, the renderer shall return empty output.

### FR-8 — Widget instance integrity

When both encoded instance data and a hash are present, the renderer shall base64-decode the data and render it only when its WordPress hash matches the supplied hash.

A hash mismatch shall return empty output. When both fields are not present, the renderer shall use an empty instance.

The hash algorithm and exact encoding behavior shall be implemented according to the existing WordPress-compatible hashing contract; the supplied analysis does not define a replacement algorithm.

### FR-9 — Widget output

The renderer shall invoke the widget with its registered ID and name, capture its output, and return the captured output.

## Login and logout rendering

### FR-10 — Current URL and wrapper state

The login/logout renderer shall build the current URL from the request host and URI.

It shall use HTTPS when the request is SSL and pass the current URL as the redirect only when `redirectToCurrent` is truthy.

The wrapper state class shall be `logged-in` or `logged-out` according to login status.

### FR-11 — Login form

For logged-out users, when `displayLoginAsForm` is non-empty, the renderer shall replace the login/logout link with a login form and add `has-login-form`.

In block themes, the renderer shall add button classes to the submit input when its type and name match the specified values.

## Post-template rendering

### FR-12 — Featured-image cache preparation

The renderer shall prepare the featured-image cache when any inner block is:

- A post-featured-image block;
- A cover block with `useFeaturedImage`; or
- A block that recursively contains either of those blocks.

### FR-13 — Post-template query selection

The renderer shall derive the pagination query key from `queryId` when present and otherwise use `query-page`.

An empty page parameter shall default to page 1. A supplied page parameter shall be cast to an integer.

When the query inherits global context, the renderer shall use the global query and clone and rewind it when already in its loop. Otherwise, it shall build a block query for the selected page.

The renderer shall return empty output when the selected query has no posts.

### FR-14 — Post-template layout

For flex layout, the renderer shall add a container class containing the configured column count and add the link-color class when link text color is set.

For grid layout with a non-empty column count, it shall add the sanitized columns class. It shall also add the responsive-grid class when minimum column width is non-empty.

### FR-15 — Post-template results

For each result, the renderer shall:

- Render inner blocks with that post’s ID and type in block context;
- Omit dynamic rendering and block-support wrappers;
- Wrap the result in a list item with post classes; and
- Add a post-specific data key when enhanced pagination is enabled.

The renderer shall restore post data after iteration and return the rendered items inside a `<ul>`.

## Query and pagination rendering

### FR-16 — Query-no-results

The renderer shall return empty output when trimmed block content is empty.

It shall derive the query-page parameter, default an empty value to page 1, and cast supplied values to an integer.

It shall use the global query when inheritance is enabled and otherwise build a block query.

It shall return empty output when the query has posts. When the query has no posts, it shall wrap the content and add the link-color class when link text color is set.

### FR-17 — Next pagination

The renderer shall derive the page key from `queryId` or default to `query-page`, with an empty page parameter defaulting to page 1.

It shall display the configured non-empty HTML-escaped label or the localized “Next Page” default. When `showLabel` is false, it shall hide the label, add an `aria-label`, and append any configured pagination arrow.

For inherited queries, it shall use the global next-posts link and cap configured maximum pages at the global query maximum.

For custom queries, it shall emit a next link only when the maximum is unset or exceeds the current page and the resulting query has pages other than the current page. It shall restore post data afterward.

When enhanced pagination is enabled, it shall add navigation, prefetch, and watch directives to the matching next-link element.

### FR-18 — Numbered pagination

The renderer shall derive the page key from `queryId` or default to `query-page`, default an empty page parameter to page 1, and cast supplied `midSize` to an integer.

For inherited queries, it shall paginate using the global query. For custom queries, it shall construct the block query and temporarily substitute it as the global query for pagination.

It shall cap the total at the query maximum unless the configured maximum is unset or lower.

For custom queries, it shall:

- Use the page key in generated links;
- Clamp the current page to at least 1;
- Add a `cst` argument on non-first pages;
- Preserve a non-empty global `paged` parameter; and
- Restore post data and the original global query.

It shall return empty output when pagination generation is empty. With enhanced pagination, it shall assign missing page-number keys and add click-navigation directives to page-number links.

### FR-19 — Previous pagination

The renderer shall derive the page key from `queryId` or default to `query-page`, with an empty page parameter defaulting to page 1.

It shall display the configured non-empty HTML-escaped label or the localized “Previous Page” default. When `showLabel` is false, it shall hide the label, add an `aria-label`, and prepend any configured pagination arrow.

For inherited queries, it shall use the global previous-posts link.

For custom queries, it shall cap the configured maximum at the query maximum and emit a link only when the current page is greater than 1 and no greater than that total. It shall restore post data afterward.

When enhanced pagination is enabled, it shall add navigation, prefetch, and watch directives to the matching previous-link element.

### FR-20 — Query totals

For inherited queries, the renderer shall use the global query and clamp the current page to at least 1.

For non-inherited queries, it shall derive the query key from `queryId` or default to `query-page`, cast the parameter to an integer with a default of 1, and build a block query.

It shall calculate:

- Range start as zero when there are no results; otherwise `(current page − 1) × posts per page + 1`;
- Range end as the lesser of `start + page size − 1` and total found posts.

For `range-display`, it shall show a single index when start equals end; otherwise it shall show the range and total.

For `total-results` and unrecognized display types, it shall show the localized singular or plural result count.

# Non-Functional Requirements

- Use Python 3.11.
- Use FastAPI for HTTP routing and request handling.
- Use PostgreSQL exclusively for persistence.
- Use SQLAlchemy with `psycopg` or `asyncpg` for PostgreSQL access.
- Use parameterized queries only.
- Use JWT Bearer authentication with PyJWT and passlib.
- Enforce role-based access control for protected operations.
- Preserve public API signatures where an existing or finalized compatibility contract defines them.
- Do not infer undocumented routes or contracts from aggregate handler counts.
- Do not claim that a legacy database schema is being migrated; no legacy database driver, database call, or schema file was identified.
- Keep block-rendering rules within the rendering boundary unless a finalized target route contract explicitly exposes them.
- Do not assume build tools or pre-existing dependencies beyond the specified target stack.
- Validate untrusted request input at API boundaries and return errors without data loss.
- Do not log credentials, bearer tokens, or other authentication secrets.
- Treat the ingest-scan findings of no PII and no credential-shaped strings as analysis results, not runtime guarantees.

# Data Model

PostgreSQL shall persist the following target entities:

- `posts`
- `pages`
- `users`
- `comments`
- `categories`
- `tags`
- `media`
- `widgets`
- `options`

The target schema is a new PostgreSQL design and is not a direct extraction of a legacy schema.

Each resource shall have a stable primary identifier and a persisted representation sufficient to satisfy its finalized WordPress-compatible API contract. Resource-specific fields, nullability, indexes, uniqueness rules, and relationships shall be defined as part of that contract.

The supplied analysis does not establish legacy relationships or schema details. Therefore, no unverified foreign-key relationship is asserted here.

A conceptual ER diagram is not included because the supplied material identifies entities but does not establish their relationships.

# Migration Constraints

- Replace matrix item **`PHP (118)`** with Python 3.11, FastAPI, and PostgreSQL.
- Replace matrix item **`See source`** under Authentication with JWT Bearer authentication using PyJWT and passlib, plus role-based access control.
- Use PostgreSQL exclusively, accessed through SQLAlchemy and `psycopg` or `asyncpg`.
- Use parameterized queries only.
- Implement `/wp-json/wp/v2/*`-compatible routes for posts, pages, users, comments, categories, tags, media, widgets, and options.
- Implement `GET /health`.
- Do not treat the reported eight PHP file-routed handlers as individually known routes.
- Do not infer dynamic route patterns, methods, request schemas, response schemas, or status codes from the aggregate handler count.
- Preserve all supplied legacy block-rendering rules at the rendering boundary.
- Do not add REST endpoints solely because a block-rendering rule exists.
- Do not migrate an unidentified legacy database schema directly.
- Preserve the reported analysis baseline: 869 files walked, 118 PHP files parsed, no build tools detected, and zero dependencies detected.
- Record the ingest-scan result of no PII and no credential-shaped strings as analysis metadata only.
- Implement the target authentication and authorization design from the HITL decision rather than preserving legacy cookie/nonce authentication.
- Define resource fields, relationships, and operation-level permissions in the finalized compatibility and security contract before implementation.

# Open Questions

1. What exact fields, filtering, ordering, pagination, response formats, and error behavior are required for each WordPress-compatible resource route?  
   **Blocking:** false. The entity scope and route family are fixed, but the detailed compatibility contract is not present in the supplied material.  
   **Needs:** API and product owners.

2. What fields, keys, constraints, indexes, and relationships should each PostgreSQL resource table contain?  
   **Blocking:** false. PostgreSQL and the entity list are fixed, but the finalized resource contracts do not define the complete schema.  
   **Needs:** Data owner and API owner.

3. What precise role or capability permissions apply to each protected operation beyond the specified `edit_theme_options` widget-preview check?  
   **Blocking:** false. JWT authentication and RBAC are fixed, but operation-level permissions are not defined.  
   **Needs:** Product and security owners.

4. What exact WordPress-compatible hash algorithm and input encoding must be used for widget instance validation?  
   **Blocking:** false. The required comparison behavior is defined, but the supplied rule does not specify a replacement algorithm or encoding.  
   **Needs:** WordPress compatibility owner.

```prd-envelope
{"acceptance_criteria":[{"criterion":"The service exposes GET /health.","evidence":["operator"]},{"criterion":"The service provides WordPress-compatible route families for posts, pages, users, comments, categories, tags, media, widgets, and options.","evidence":["operator"]},{"criterion":"PHP (118) is replaced by Python 3.11, FastAPI, and PostgreSQL.","evidence":["matrix:PHP (118)","operator"]},{"criterion":"Authentication item See source is replaced by JWT Bearer authentication using PyJWT and passlib with role-based access control.","evidence":["matrix:See source","operator"]},{"criterion":"The service uses PostgreSQL through SQLAlchemy and psycopg or asyncpg and uses parameterized queries.","evidence":["operator"]},{"criterion":"The ingest scan reports no PII and no credential-shaped strings as analysis results, not runtime behavior.","evidence":["context:Ingest scan"]},{"criterion":"The widget renderer follows the specified id, idBase, sidebar, widget availability, and immediate-return behavior.","evidence":["wp-includes/blocks/legacy-widget.php:22-37"]},{"criterion":"Widget instance data is rendered only when its decoded WordPress hash matches the supplied hash.","evidence":["wp-includes/blocks/legacy-widget.php:39-47"]},{"criterion":"Widget preview requires a non-empty parameter and edit_theme_options, then defines IFRAME_REQUEST and renders the registered legacy-widget block.","evidence":["wp-includes/blocks/legacy-widget.php:82-91","wp-includes/blocks/legacy-widget.php:140-152"]},{"criterion":"The widget is rendered with its registered ID and name and its captured output is returned.","evidence":["wp-includes/blocks/legacy-widget.php:49-56"]},{"criterion":"Login/logout rendering uses an SSL-aware current URL, conditionally applies redirectToCurrent, and sets logged-in or logged-out wrapper state.","evidence":["wp-includes/blocks/loginout.php:19-32"]},{"criterion":"The login form is limited to logged-out users with non-empty displayLoginAsForm and applies the specified form and submit-input classes.","evidence":["wp-includes/blocks/loginout.php:34-54"]},{"criterion":"Post-template rendering preserves featured-image cache preparation, query selection, pagination defaults, layout classes, result context, wrappers, post-data restoration, and ul output.","evidence":["wp-includes/blocks/post-template.php:17-149"]},{"criterion":"Query-no-results rendering preserves empty-content handling, query selection, no-post behavior, wrapping, and link-color behavior.","evidence":["wp-includes/blocks/query-no-results.php:21-49"]},{"criterion":"Next pagination preserves page-key derivation, label and accessibility behavior, query limits, link conditions, state restoration, and enhanced directives.","evidence":["wp-includes/blocks/query-pagination-next.php:21-84"]},{"criterion":"Numbered pagination preserves query selection, maximum capping, custom link arguments, state restoration, empty output, and enhanced navigation behavior.","evidence":["wp-includes/blocks/query-pagination-numbers.php:21-118"]},{"criterion":"Previous pagination preserves page-key derivation, label and accessibility behavior, query limits, link conditions, state restoration, and enhanced directives.","evidence":["wp-includes/blocks/query-pagination-previous.php:19-77"]},{"criterion":"Query totals preserve query selection, range calculation, and singular/plural result display.","evidence":["wp-includes/blocks/query-total.php:21-68"]}],"open_questions":[{"question":"What exact fields, filtering, ordering, pagination, response formats, and error behavior are required for each WordPress-compatible resource route?","blocking":false,"needs":"API and product owners"},{"question":"What fields, keys, constraints, indexes, and relationships should the PostgreSQL resource table contain?","blocking":false,"needs":"Data owner and API owner"},{"question":"What precise role or capability permissions apply to each protected operation beyond edit_theme_options for widget preview?","blocking":false,"needs":"Product and security owners"},{"question":"What exact WordPress-compatible hash algorithm and input encoding must be used for widget instance validation?","blocking":false,"needs":"WordPress compatibility owner"}]}
```

## Tracked open questions

Answer at this gate with one line per question: `Q<n>: <answer>`. Only an explicit answer closes a question.

| ID | Question | Blocking | Status | Answer |
|---|---|---|---|---|
| Q1 | What authentication mechanism and target design should replace the legacy authentication layer? | yes | open |  |
| Q2 | What authentication behavior is present in the source and must be preserved? | yes | open |  |
| Q3 | What are the eight handlers’ paths, methods, request and response contracts, and dynamic route patterns? | yes | open |  |
| Q4 | What PostgreSQL schema, if any, is required by the target implementation? | yes | open |  |
| Q5 | What are the exact paths, HTTP methods, request schemas, response schemas, status codes, content types, and dynamic patterns for the eight handlers? | no | open |  |
| Q6 | Which exact WordPress-compatible fields are required for each resource beyond the entities and behavior defined here? | no | open |  |
| Q7 | What exact fields, filtering, ordering, pagination, response formats, and error behavior are required for each /wp-json/wp/v2 resource route? | no | open |  |
| Q8 | What are the paths, methods, and request/response contracts for the eight detected file-routed handlers, and which of them belong in the target service? | no | open |  |
| Q9 | What fields, keys, and relationships should the PostgreSQL schema use for the specified entities? | no | open |  |
| Q10 | What exact fields, filtering, ordering, pagination, response formats, and error behavior are required for each resource route? | no | open |  |
| Q11 | Which exact source files define the eight detected PHP file-routed handlers and their individual contracts? | no | open |  |
| Q12 | What target fields, keys, relationships, indexes, and join-table names should the PostgreSQL schema use? | no | open |  |
| Q13 | What fields, keys, constraints, indexes, and relationships should the PostgreSQL schema use? | no | open |  |
| Q14 | What precise role or capability permissions apply to each protected operation beyond the specified edit_theme_options widget-preview check? | no | open |  |
| Q15 | What exact fields, filtering, ordering, pagination, response formats, and error behavior are required for each WordPress-compatible resource route? | no | open |  |
| Q16 | What fields, keys, constraints, indexes, and relationships should the PostgreSQL resource table contain? | no | open |  |
| Q17 | What precise role or capability permissions apply to each protected operation beyond edit_theme_options for widget preview? | no | open |  |
| Q18 | What exact WordPress-compatible hash algorithm and input encoding must be used for widget instance validation? | no | open |  |


## Goal quality (advisory)
An unattended run holds at this gate while evidence or threshold is missing.
- scope: nothing names what is out of scope

## 🐟 EGM Goldfish Review

EGM Goldfish Review: CHANGES REQUESTED
Blocking findings: 13, Advisory findings: 15

Blocking Issues:
- [egm-design] [BLOCKING] The specification declares essential API-contract questions non-blocking. Fields, methods, filtering, orderin
- [egm-design] [BLOCKING] The PostgreSQL schema is intentionally unspecified. Primary-key types, required fields, constraints, indexes,
- [egm-design] [BLOCKING] Authentication is incomplete. Token issuance/refresh, password hashing parameters, signing algorithm, key sto
- [egm-design] [BLOCKING] Authorization is incomplete beyond one widget capability. CRUD permissions for users, posts, comments, media,
- [egm-design] [BLOCKING] The widget and block-rendering requirements depend on WordPress runtime behavior that is not defined for Pyth
- [egm-design] [BLOCKING] Several rendering requirements refer to “specified values,” “existing contracts,” or “finalized” behavior tha
- [egm-design] [BLOCKING] FR-16 is internally ambiguous: it says to “return empty output when the query has posts” and then describes o
- [egm-design] [BLOCKING] Media persistence and delivery are unspecified. The design lists a `media` table but does not define binary s
- [egm-design] [BLOCKING] There is no migration, transaction, or deployment strategy for PostgreSQL. Connection pooling, async versus s
- [egm-implementation-readiness] [BLOCKING] The specification explicitly leaves the route contract undefined: methods, paths, request and response schema

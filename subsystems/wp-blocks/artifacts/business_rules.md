## wp-includes/blocks/legacy-widget.php
- If `id` is present, render that widget using its discovered sidebar and return immediately; otherwise, missing `idBase`, or an unavailable widget key/object, produces an empty string. [wp-includes/blocks/legacy-widget.php:22-37]
- When both encoded instance data and a hash are present, base64-decode the data and render only if its WordPress hash matches the supplied hash; a mismatch returns empty output. Without both fields, use an empty instance. [wp-includes/blocks/legacy-widget.php:39-47]
- Render the widget with its registered ID and name, capturing and returning its output. [wp-includes/blocks/legacy-widget.php:49-56]
- A preview request does nothing unless the query parameter is non-empty and the user can `edit_theme_options`; permitted requests define `IFRAME_REQUEST`, render the registered legacy-widget block from the parameter, and exit. [wp-includes/blocks/legacy-widget.php:82-91] [wp-includes/blocks/legacy-widget.php:140-152]

## wp-includes/blocks/loginout.php
- Build the current URL from the request host and URI, using HTTPS when the request is SSL; pass it as the redirect only when `redirectToCurrent` is truthy. [wp-includes/blocks/loginout.php:19-32]
- Set the wrapper state class to `logged-in` or `logged-out` according to login status. [wp-includes/blocks/loginout.php:26-32]
- Only for logged-out users with `displayLoginAsForm` non-empty, replace the login/logout link with a login form and add `has-login-form`; in block themes, add button classes to the submit input when it matches the specified type and name. [wp-includes/blocks/loginout.php:34-54]

## wp-includes/blocks/post-template.php
- Featured-image cache preparation is required if any inner block is a post-featured-image block, a cover block with `useFeaturedImage`, or contains such a block recursively. [wp-includes/blocks/post-template.php:17-34] [wp-includes/blocks/post-template.php:79-81]
- Derive the pagination query key from `queryId` when present, otherwise use `query-page`; an empty page parameter defaults to page 1, and a supplied value is cast to integer. [wp-includes/blocks/post-template.php:49-52]
- If the query inherits global context, use the global query; when already in its loop, clone and rewind it. Otherwise build a block query for the selected page. Return empty output when the selected query has no posts. [wp-includes/blocks/post-template.php:54-77]
- For flex layout, add a container class with the configured column count; add link-color class when link text color is set. For grid layout with a non-empty column count, add the sanitized columns class; also add the responsive-grid class when minimum column width is non-empty. [wp-includes/blocks/post-template.php:83-101]
- For each result, render inner blocks with that post’s ID and type in block context, without dynamic rendering or block-support wrappers; wrap output in a list item with post classes. Enhanced pagination adds a post-specific data key. [wp-includes/blocks/post-template.php:103-135]
- Restore post data after iterating, then return the rendered items inside a `<ul>`. [wp-includes/blocks/post-template.php:137-149]

## wp-includes/blocks/query-no-results.php
- Return empty output if trimmed block content is empty. [wp-includes/blocks/query-no-results.php:21-24]
- Use page 1 when the derived query-page parameter is empty; otherwise cast it to integer. Use the global query when inheritance is enabled, or build a block query otherwise. [wp-includes/blocks/query-no-results.php:26-37]
- Return empty output when the query has posts; otherwise wrap the content, adding the link-color class if link text color is set. [wp-includes/blocks/query-no-results.php:39-49]

## wp-includes/blocks/query-pagination-next.php
- Derive the page key from `queryId` or default to `query-page`; an empty page parameter defaults to 1. [wp-includes/blocks/query-pagination-next.php:21-25]
- Show the configured non-empty label (HTML-escaped), or the localized “Next Page” default; hide it when `showLabel` is false, then add an aria-label when hidden and append any pagination arrow. [wp-includes/blocks/query-pagination-next.php:27-39]
- For inherited queries, use the global next-posts link and cap configured maximum pages at the global query’s maximum. For custom queries, emit a next link only if the maximum is unset or exceeds the current page and the resulting query has pages other than the current page; restore post data afterward. [wp-includes/blocks/query-pagination-next.php:42-68]
- With enhanced pagination enabled, add navigation, prefetch, and watch directives to the matching next-link element. [wp-includes/blocks/query-pagination-next.php:70-84]

## wp-includes/blocks/query-pagination-numbers.php
- Derive the page key from `queryId` or default to `query-page`; an empty page parameter defaults to 1. Use `midSize` as an integer when supplied. [wp-includes/blocks/query-pagination-numbers.php:21-30]
- For inherited queries, paginate using the global query; for custom queries, construct the block query and temporarily substitute it as the global query for pagination. In either case, cap the total at the query’s maximum unless the configured maximum is unset or lower. [wp-includes/blocks/query-pagination-numbers.php:31-59]
- For custom queries, use the page key in generated links, clamp the current page to at least 1, add a `cst` argument on non-first pages, and preserve a non-empty global `paged` parameter. Restore post data and the original global query afterward. [wp-includes/blocks/query-pagination-numbers.php:60-91]
- Return empty output when pagination generation is empty. With enhanced pagination, assign missing page-number keys and add click navigation directives to page-number links. [wp-includes/blocks/query-pagination-numbers.php:93-118]

## wp-includes/blocks/query-pagination-previous.php
- Derive the page key from `queryId` or default to `query-page`; an empty page parameter defaults to 1. [wp-includes/blocks/query-pagination-previous.php:19-24]
- Show the configured non-empty label (HTML-escaped), or the localized “Previous Page” default; hide it when `showLabel` is false, then add an aria-label when hidden and prepend any pagination arrow. [wp-includes/blocks/query-pagination-previous.php:24-35]
- For inherited queries, use the global previous-posts link. For custom queries, cap the configured maximum at the query’s maximum and emit a link only when the current page is greater than 1 and no greater than that total; restore post data. [wp-includes/blocks/query-pagination-previous.php:37-61]
- With enhanced pagination enabled, add navigation, prefetch, and watch directives to the matching previous-link element. [wp-includes/blocks/query-pagination-previous.php:63-77]

## wp-includes/blocks/query-total.php
- For inherited queries, use the global query and clamp the current page to at least 1; otherwise derive the query key from `queryId` or default to `query-page`, cast its parameter to integer (default 1), and build a block query. [wp-includes/blocks/query-total.php:21-31]
- Compute the displayed range start as zero for no results, otherwise `(current page − 1) × posts per page + 1`; compute end as the lesser of start plus page size minus one and total found posts. [wp-includes/blocks/query-total.php:33-38]
- For `range-display`, show a single index when start equals end, otherwise show start–end and total. For `total-results` and any unrecognized display type, show the localized singular/plural result count. [wp-includes/blocks/query-total.php:40-68]
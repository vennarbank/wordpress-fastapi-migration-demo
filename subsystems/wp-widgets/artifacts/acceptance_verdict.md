FAIL: Legacy classification does not detect non-exempt elements with empty trimmed text when they are unclosed.

- Widget registration runs the parent registration first, registers hooks once, and hooks preview scripts only in preview mode.: met — `register_widget` calls `parent_register()` first, guards `register_hooks()` with `hooks_registered`, and calls `register_preview()` only when `preview_mode` is true.
- Legacy classification follows the documented visual, filter, text, parsing, element, and attribute rules.: not met — `_Classifier` only checks empty content in `handle_endtag`; an unclosed non-exempt element containing no text is not marked legacy, though the documented rule requires it.
- On non-singular views, gallery id becomes -1 only when id and include are both empty; otherwise attributes are unchanged.: met — `gallery_attrs` assigns `id: -1` only when not singular and both `attrs.get("id")` and `attrs.get("include")` are empty; otherwise it returns `attrs`.
- Visual mode is enabled and instance values upgraded exactly under the documented conditions.: met — `visual_mode` enables when both `visual` and `filter` are truthy or `filter == "content"` and upgrades enabled instances to `filter=True`, `visual=True`.

FAIL: Visual rendering does not use the shortcode-filter suppression helper.

- Visual mode temporarily removes an existing widget_text do_shortcode filter and restores it at its original priority.: not met — `shortcode_filter_suppressed` can remove and restore the callback, but `render` never invokes it.
- Rendering sets and restores the documented global post and installs and removes the gallery guard around content processing.: met — `render` sets `context["post"]`, enables the gallery guard before processing, then restores the post and disables the guard in `finally`.
- Title and text default to empty strings and pass through their documented filters.: met — `render` uses empty-string defaults and passes title and text through `title_filter` and `text_filter`.
- Text processing applies visual, paragraph, shortcode, and shortcode-unautop behavior under the documented conditions.: met — `render` processes visual text through `content_filter`; legacy text conditionally applies shortcode handling and paragraph processing, including shortcode-unautop when auto-paragraphs are enabled.

FAIL: Only the media-width criterion is demonstrated; the second handler’s POST route and a separate credential scan are missing.
- Rendered output injects max-width style into matching video, iframe, object, and embed opening tags.: met — `_inject_media_width` matches all four tags and adds `max-width:100%` when absent.
- Both PHP file-routed handlers are ported to FastAPI routing, with dynamic route patterns manually confirmed.: not met — the first handler has GET and POST routes, but the text-widget handler shown has only GET; no manual confirmation of dynamic route patterns is shown.
- Generated output is scanned separately for credential-shaped strings, and any detected strings block acceptance.: not met — the shown CI workflow runs compileall and pytest but has no credential-string scan.
"""Python implementation of the documented text-widget compatibility rules."""
from contextlib import contextmanager
from html.parser import HTMLParser
import re

_ALLOWED = {"strong", "em", "b", "i", "u", "s", "ul", "ol", "li", "hr", "abbr", "acronym", "code", "dfn", "a", "img"}
_ALLOWED_ATTRS = {"a": {"href"}, "img": {"src", "alt"}}
_EMPTY_EXEMPT = {"img", "hr", "iframe"}


class _Classifier(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.legacy, self.stack, self.empty = False, [], []

    def _check(self, tag, attrs):
        if tag not in _ALLOWED or any(name not in _ALLOWED_ATTRS.get(tag, set()) for name, _ in attrs):
            self.legacy = True

    def handle_starttag(self, tag, attrs):
        self._check(tag, attrs)
        if tag not in _EMPTY_EXEMPT:
            self.stack.append(tag)
            self.empty.append(True)

    def handle_startendtag(self, tag, attrs):
        self._check(tag, attrs)

    def handle_endtag(self, tag):
        if tag in self.stack:
            index = len(self.stack) - 1 - self.stack[::-1].index(tag)
            if self.empty[index]:
                self.legacy = True
            del self.stack[index:]
            del self.empty[index:]

    def handle_data(self, data):
        if data.strip():
            self.empty = [False] * len(self.empty)


def is_legacy(instance, auto_paragraphs=True, parser_available=True):
    text = str(instance.get("text") or "")
    if "visual" in instance and not instance["visual"]:
        return True
    if instance.get("filter") == "content" or not text:
        return False
    if (not auto_paragraphs and "\n" in text.strip()) or "<!--" in text or not parser_available:
        return True
    parser = _Classifier()
    try:
        parser.feed(text)
        parser.close()
    except Exception:
        return True
    return parser.legacy or any(parser.empty)


def gallery_attrs(attrs, singular=False):
    return {**attrs, "id": -1} if not singular and not attrs.get("id") and not attrs.get("include") else attrs


def visual_mode(instance):
    enabled = bool((instance.get("visual") and instance.get("filter")) or instance.get("filter") == "content")
    if enabled:
        instance["filter"], instance["visual"] = True, True
    return enabled


def register_widget(parent_register, register_hooks, register_preview, preview_mode, state):
    """Run parent registration first; hooks are idempotent and preview-only."""
    parent_register()
    if not state.get("hooks_registered"):
        register_hooks()
        state["hooks_registered"] = True
    if preview_mode:
        register_preview()


@contextmanager
def shortcode_filter_suppressed(filters, name="widget_text", callback="do_shortcode"):
    """Temporarily remove and restore a registered callback at its original priority."""
    priority = next((p for p, callbacks in filters.get(name, {}).items() if callback in callbacks), None)
    if priority is not None:
        filters[name][priority].remove(callback)
    try:
        yield
    finally:
        if priority is not None:
            filters.setdefault(name, {}).setdefault(priority, []).append(callback)


def _wpautop(text):
    text = text.strip()
    if not text:
        return ""
    blocks = re.split(r"\n\s*\n", text)
    block_tags = r"address|article|aside|blockquote|div|h[1-6]|hr|ol|p|pre|table|ul"
    return "\n\n".join(block if re.match(rf"^<(?:{block_tags})\b", block, re.I) else "<p>" + block.replace("\n", "<br />\n") + "</p>" for block in blocks)


def _shortcode_unautop(text):
    return re.sub(r"<p>\s*(\[[^\]]+\])\s*</p>", r"\1", text, flags=re.I)


def _inject_media_width(text):
    def inject(match):
        tag, attrs = match.group(1), match.group(2)
        style = re.search(r"\bstyle\s*=\s*([\"'])(.*?)\1", attrs, re.I)
        if style:
            declaration = style.group(2)
            if not re.search(r"(?:^|;)\s*max-width\s*:", declaration, re.I):
                declaration = declaration.rstrip().rstrip(";") + ";max-width:100%;"
                attrs = attrs[:style.start(2)] + declaration + attrs[style.end(2):]
        else:
            attrs = ' style="max-width:100%;"' + attrs
        return "<" + tag + attrs + ">"
    return re.sub(r"<(video|iframe|object|embed)\b([^>]*)>", inject, text, flags=re.I)


def render(instance, *, title_filter=lambda x: x, text_filter=lambda x: x, content_filter=lambda x: x,
           shortcode_filter=None, content_has_shortcode_filter=True, auto_paragraphs=True,
           shortcode_filter_present=False, context=None, queried_object=None, singular=False,
           gallery_guard=None):
    title = title_filter(str(instance.get("title") or ""))
    text = text_filter(str(instance.get("text") or ""))
    visual = visual_mode(instance)
    previous = context.get("post") if context is not None else None
    if context is not None:
        context["post"] = queried_object if singular else None
    if gallery_guard is not None:
        gallery_guard(True)
    try:
        if visual:
            if content_has_shortcode_filter:
                text = content_filter(text)
            # widget_text_content may already apply do_shortcode; do not run it twice.
            if shortcode_filter and content_has_shortcode_filter and not shortcode_filter_present:
                text = shortcode_filter(text)
        elif instance.get("filter"): 
            if auto_paragraphs:
                text = _shortcode_unautop(text)
            if shortcode_filter and content_has_shortcode_filter and not shortcode_filter_present:
                text = shortcode_filter(text)
            if auto_paragraphs:
                text = _wpautop(text)
    finally:
        if gallery_guard is not None:
            gallery_guard(False)
        if context is not None:
            context["post"] = previous
    return {"title": title, "text": _inject_media_width(text)}

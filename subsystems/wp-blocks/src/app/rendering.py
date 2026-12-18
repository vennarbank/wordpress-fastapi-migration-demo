"""Pure helpers for legacy WordPress block-rendering behavior."""

import base64
import hashlib
import html
import re
from typing import Any, Callable, Iterable


def page_key(query_id: Any) -> str:
    return f"query-{query_id}" if query_id is not None else "query-page"


def page_number(params: dict, key: str) -> int:
    value = params.get(key)
    if value in (None, ""):
        return 1
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def render_widget(*, widget_id=None, id_base=None, sidebar=None, instance=None,
                  encoded=None, supplied_hash=None, hash_key="", widget=None):
    if widget_id is not None:
        if widget is None:
            return ""
        return widget(widget_id, sidebar, instance or {})
    if not id_base or widget is None:
        return ""
    if encoded is not None and supplied_hash is not None:
        try:
            decoded = base64.b64decode(encoded, validate=True)
        except (ValueError, TypeError):
            return ""
        expected = hashlib.md5((decoded.decode("latin1") + hash_key).encode()).hexdigest()
        if expected != supplied_hash:
            return ""
        instance = decoded
    else:
        instance = {}
    return widget(id_base, sidebar, instance)


def preview_widget(parameter: str | None, can_edit: bool, renderer: Callable[[str], str]) -> str:
    if not parameter or not can_edit:
        return ""
    return renderer(parameter)


def needs_featured_image_cache(blocks: list[dict]) -> bool:
    for block in blocks:
        name, attrs = block.get("name"), block.get("attrs", {})
        if name == "core/post-featured-image" or (name == "core/cover" and attrs.get("useFeaturedImage")):
            return True
        if needs_featured_image_cache(block.get("innerBlocks", [])):
            return True
    return False


def query_layout_classes(layout: dict, link_color: str | None = None) -> list[str]:
    classes = []
    kind = layout.get("type")
    if kind == "flex":
        classes.append(f"is-flex-container columns-{layout.get('columnCount', 3)}")
    elif kind == "grid":
        columns = layout.get("columnCount")
        if columns not in (None, ""):
            safe = re.sub(r"[^a-zA-Z0-9_-]", "", str(columns))
            classes.append(f"is-grid columns-{safe}")
        if layout.get("minimumColumnWidth"):
            classes.append("are-vertically-aligned-center")
    if link_color:
        classes.append(f"has-{link_color}-color")
    return classes


def post_template(items: list[dict], render_inner, *, enhanced=False) -> str:
    output = []
    for post in items:
        key = f' data-wp-key="post-{html.escape(str(post["id"]), quote=True)}"' if enhanced else ""
        content = render_inner(post["id"], post.get("type", "post"))
        classes = html.escape(" ".join(post.get("classes", [])), quote=True)
        output.append(f'<li class="{classes}"{key}>{content}</li>')
    return "<ul>" + "".join(output) + "</ul>" if output else ""


def no_results(content: str, has_posts: bool, link_color: str | None = None) -> str:
    if not content.strip() or has_posts:
        return ""
    color = f" has-{html.escape(link_color)}-color" if link_color else ""
    return f'<div class="wp-block-query-no-results{color}">{content}</div>'


def pagination_label(label: str | None, default: str, show_label: bool, arrow: str = "", *, previous=False) -> tuple[str, str]:
    text = html.escape(label) if label else default
    if show_label:
        return (arrow + text if previous else text + arrow), ""
    return arrow, f' aria-label="{html.escape(text, quote=True)}"'


def pagination_link(href: str, label: str, aria: str = "", *, enhanced=False, previous=False) -> str:
    directives = (' data-wp-on--click="actions.navigate" data-wp-on--mouseenter="actions.prefetch" '
                  'data-wp-watch="callbacks.watch"') if enhanced else ""
    relation = "previous" if previous else "next"
    return f'<a href="{html.escape(href, quote=True)}" class="wp-block-query-pagination-{relation}"{aria}{directives}>{label}</a>'


def next_link(current: int, maximum: int | None, href: str, *, inherited=False, global_maximum=None,
              label=None, show_label=True, arrow="", enhanced=False) -> str:
    limit = global_maximum if inherited and global_maximum is not None else maximum
    if limit is not None and current >= limit:
        return ""
    text, aria = pagination_label(label, "Next Page", show_label, arrow)
    return pagination_link(href, text, aria, enhanced=enhanced)


def previous_link(current: int, maximum: int | None, href: str, *, inherited=False,
                  label=None, show_label=True, arrow="", enhanced=False) -> str:
    if current <= 1 or (maximum is not None and current > maximum):
        return ""
    text, aria = pagination_label(label, "Previous Page", show_label, arrow, previous=True)
    return pagination_link(href, text, aria, enhanced=enhanced, previous=True)


def numbered_pagination(current: int, total: int, page_key_name="query-page", *, enhanced=False,
                        maximum=None) -> str:
    total = min(total, maximum) if maximum is not None else total
    if total <= 1:
        return ""
    current = max(1, current)
    links = []
    for page in range(1, total + 1):
        query = f"?{html.escape(page_key_name)}={page}"
        if page > 1:
            query += "&cst=1"
        key = f' data-wp-key="page-{page}"' if enhanced else ""
        directives = ' data-wp-on--click="actions.navigate"' if enhanced else ""
        links.append(f'<a href="{query}" class="page-numbers"{key}{directives}>{page}</a>')
    return "".join(links)


def query_total(page: int, page_size: int, found: int, display: str = "total-results") -> str:
    page = max(1, page)
    start = 0 if found == 0 else (page - 1) * page_size + 1
    end = min(start + page_size - 1, found) if found else 0
    if display == "range-display":
        return str(start) if start == end else f"{start}–{end} of {found}"
    return f"{found} result" if found == 1 else f"{found} results"


def loginout(*, host: str, uri: str, ssl: bool, logged_in: bool,
             redirect_to_current=False, display_login_as_form=False,
             block_theme=False) -> tuple[str, str, str | None]:
    url = f"{'https' if ssl else 'http'}://{host}{uri}"
    state = "logged-in" if logged_in else "logged-out"
    if not logged_in and display_login_as_form:
        button = ' class="wp-element-button"' if block_theme else ""
        form = f'<form class="login-form" action="{html.escape(url, quote=True)}" method="post"><input type="submit" name="wp-submit" value="Log In"{button}></form>'
        return state + " has-login-form", form, url if redirect_to_current else None
    return state, f'<a href="{html.escape(url, quote=True)}">{"Log out" if logged_in else "Log in"}</a>', url if redirect_to_current else None

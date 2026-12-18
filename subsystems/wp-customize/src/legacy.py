"""Framework-independent implementations of documented legacy behavior."""
from __future__ import annotations

import html
import re
import uuid
from typing import Any

import jwt
from passlib.context import CryptContext

_PASSWORDS = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")


def hash_password(password: str) -> str:
    """Hash a password using passlib; callers define production parameters."""
    if not isinstance(password, str) or not password:
        raise ValueError("password must be a non-empty string")
    return _PASSWORDS.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return _PASSWORDS.verify(password, password_hash)
    except (TypeError, ValueError):
        return False


_WIDGET_BASES = (
    "archives", "calendar", "categories", "custom_html", "media_audio",
    "media_gallery", "media_image", "media_video", "nav_menu", "pages",
    "recent_comments", "recent_posts", "rss", "search", "tag_cloud", "text",
)
_WIDGET_PATTERNS = tuple(
    re.compile(rf"^widget_{re.escape(base)}\[\d+\]$") for base in _WIDGET_BASES
) + (re.compile(r"^sidebars_widgets\[[^\[\]]+\]$"),)
_KEY = re.compile(r"[^a-z0-9_-]", re.IGNORECASE)


def _key(value: Any) -> str:
    return "" if value is None else _KEY.sub("", str(value)).lower()[:200]


def _boolean(value: Any, default: bool) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        value = value.strip().lower()
        if value in {"true", "1", "yes", "on"}:
            return True
        if value in {"false", "0", "no", "off", ""}:
            return False
    if isinstance(value, (int, float)):
        return value != 0
    return default


def customize_args(args: dict[str, Any] | None = None, request: dict[str, Any] | None = None,
                   *, active_theme: str = "default", block_theme: bool = False) -> dict[str, Any]:
    """Resolve Customizer defaults, precedence, and component selection."""
    args, request = dict(args or {}), dict(request or {})
    theme = args.get("theme")
    if theme is None:
        theme = request.get("customize_theme", request.get("theme"))
    theme = str(theme or "")
    # WordPress validate_file rejects traversal, separators, control characters, and invalid names.
    valid_theme = bool(theme) and ".." not in theme and not any(
        char in theme for char in "/\\\x00\x01\x02\x03\x04\x05\x06\x07\x08\x09\x0a\x0b\x0c\x0d\x0e\x0f\x10\x11\x12\x13\x14\x15\x16\x17\x18\x19\x1a\x1b\x1c\x1d\x1e\x1f\x7f"
    )
    result = {
        "changeset_uuid": args["changeset_uuid"] if "changeset_uuid" in args else str(uuid.uuid4()),
        "theme": theme if valid_theme else (active_theme or "default"),
        "messenger_channel": _key(args.get("messenger_channel", request.get("customize_messenger_channel", ""))),
        "settings_previewed": _boolean(args.get("settings_previewed", True), True),
        "autosaved": _boolean(args.get("autosaved", False), False),
        "branching": _boolean(args.get("branching", True), True),
        "previewing": False,
        "components": ["nav_menus"],
        "instantiated_components": ["nav_menus", "selective_refresh"],
        "callbacks": ["setup_theme", "wp_loaded"],
        "disabled_actions": ["init:wp_cron", "admin_init:_maybe_update_core"],
    }
    if not block_theme:
        result["components"].append("widgets")
        result["instantiated_components"].append("widgets")
    return result


def widget_setting_type(setting_id: str) -> str | None:
    for pattern in _WIDGET_PATTERNS:
        if pattern.fullmatch(setting_id):
            return "widget" if setting_id.startswith("widget_") else "sidebar"
    return None


def discovered_widget_settings(post_values: dict[str, Any], widget_id: str | None = None) -> list[str]:
    found = {key for key in post_values if widget_setting_type(key)}
    if widget_id:
        match = re.fullmatch(r"([A-Za-z0-9_-]+)-(\d+)", widget_id)
        if match:
            candidate = f"widget_{match.group(1)}[{match.group(2)}]"
            if widget_setting_type(candidate):
                found.add(candidate)
    return sorted(found)


def post_value(post: dict[str, Any], key: str, default: Any = None) -> Any:
    """Return a POST value with WordPress-style recursive unslashing."""
    if key not in post:
        return default

    def unslash(value: Any) -> Any:
        if isinstance(value, str):
            return value.replace("\\\\", "\\").replace('\\"', '"').replace("\\'", "'")
        if isinstance(value, list):
            return [unslash(item) for item in value]
        if isinstance(value, dict):
            return {item_key: unslash(item) for item_key, item in value.items()}
        return value

    return unslash(post[key])


def menu_request_types(data: dict[str, Any], *, authorized: bool = True, nonce_valid: bool = True) -> list[dict[str, str]] | None:
    if not authorized or not nonce_valid:
        return None
    requested = data.get("item_types")
    if requested is None and data.get("type") and data.get("object"):
        requested = [{"type": data["type"], "object": data["object"]}]
    if not isinstance(requested, list):
        return None
    result = []
    for item in requested:
        if not isinstance(item, dict) or not item.get("type") or not item.get("object"):
            return None
        item_type, item_object = _key(item["type"]), _key(item["object"])
        if not item_type or not item_object:
            return None
        result.append({"type": item_type, "object": item_object})
    return result


def menu_search_values(search: Any, page: Any = 1) -> tuple[str, int] | None:
    """Normalize the documented menu-search inputs."""
    if not isinstance(search, str) or not search.strip():
        return None
    try:
        if isinstance(page, bool):
            normalized_page = 1
        elif isinstance(page, (int, float)):
            normalized_page = max(1, abs(int(page)))
        elif isinstance(page, str) and re.fullmatch(r"[+-]?\d+", page.strip()):
            normalized_page = max(1, abs(int(page)))
        else:
            normalized_page = 1
    except (TypeError, ValueError, OverflowError):
        normalized_page = 1
    cleaned = re.sub(r"<[^>]*>", "", search)
    cleaned = re.sub(r"[\x00-\x1f\x7f]", "", cleaned)
    return html.unescape(cleaned).strip(), normalized_page


def bearer_capabilities(token: str, *, key: str, algorithm: str = "HS256", issuer: str = "legacy-api", audience: str = "legacy-api") -> set[str]:
    """Validate a Bearer JWT and return capabilities represented by its claims."""
    if token.lower().startswith("bearer "):
        token = token[7:].strip()
    try:
        claims = jwt.decode(token, key, algorithms=[algorithm], issuer=issuer, audience=audience, options={"require": ["exp", "iss", "aud"]})
    except jwt.PyJWTError as exc:
        raise ValueError("invalid authorization token") from exc
    roles = claims.get("roles", [])
    mapping = {"administrator": {"edit_theme_options"}, "editor": {"edit_theme_options"}, "author": set(), "contributor": set(), "subscriber": set()}
    if not isinstance(roles, list) or any(not isinstance(role, str) or role not in mapping for role in roles):
        raise ValueError("invalid roles claim")
    capabilities = claims.get("capabilities")
    if capabilities is not None and (not isinstance(capabilities, list) or any(not isinstance(item, str) for item in capabilities)):
        raise ValueError("invalid capabilities claim")
    result = set().union(*(mapping[role] for role in roles)) if roles else set()
    if capabilities is not None:
        result &= set(capabilities)
    return result

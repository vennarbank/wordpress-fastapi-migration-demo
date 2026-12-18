"""Pure header-image model operations translated from the legacy Customizer models."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import PurePosixPath
from typing import Any

_RANDOM_CHOICE = re.compile(r"^random-(uploaded|default)-image$")
_PROTOCOL = re.compile(r"^https?://", re.IGNORECASE)


def _strip_protocol(url: str) -> str:
    return _PROTOCOL.sub("", url)


def _filename(url: str) -> str:
    return PurePosixPath(url.split("?", 1)[0].rstrip("/")).name


def image_defaults(**values: Any) -> dict[str, Any]:
    return {
        "attachment_id": 0,
        "url": "",
        "thumbnail": "",
        "timestamp": datetime.now(timezone.utc).timestamp(),
        "choice": "",
        "selected": False,
        "random": False,
        **values,
    }


def should_be_cropped(image: dict[str, Any], theme: dict[str, Any]) -> bool:
    width, height = image.get("width", 0), image.get("height", 0)
    theme_width, theme_height = theme.get("width", 0), theme.get("height", 0)
    flexible_width = bool(theme.get("flex_width"))
    flexible_height = bool(theme.get("flex_height"))
    if (
        (flexible_width and flexible_height)
        or (flexible_width and theme_height == height)
        or (flexible_height and theme_width == width)
        or (theme_width == width and theme_height == height)
    ):
        return False
    return width > theme_width


def initialize_choices(
    data: list[dict[str, Any]] | None = None,
    *,
    current_choice: str = "",
    header_image: str = "",
    initial_choice: str = "",
    type: str = "uploaded",
) -> list[dict[str, Any]]:
    items = [dict(item) for item in (data or [])]
    if _RANDOM_CHOICE.match(current_choice):
        current_choice = header_image
    current = _strip_protocol(current_choice)
    for index, item in enumerate(items):
        if not item.get("attachment_id"):
            item["defaultName"] = index
        item.setdefault("timestamp", 0)
        item["choice"] = _filename(item.get("url", ""))
        item["selected"] = _strip_protocol(item.get("url", "")) == current
    items.sort(key=lambda item: item.get("timestamp", 0), reverse=True)
    deduplicated: list[dict[str, Any]] = []
    seen_attachments: set[Any] = set()
    for item in items:
        attachment_id = item.get("attachment_id")
        if attachment_id:
            if attachment_id in seen_attachments:
                continue
            seen_attachments.add(attachment_id)
        deduplicated.append(item)
    items = deduplicated
    if items:
        items.append({
            "choice": f"random-{type}-image",
            "timestamp": 0,
            "width": 245,
            "height": 41,
            "random": True,
            "selected": initial_choice == type,
        })
    return items


def hide_header(settings: dict[str, Any]) -> None:
    settings["choice"] = ""
    settings["header_image"] = "remove-header"
    settings["header_image_data"] = "remove-header"


def save_image(image: dict[str, Any], settings: dict[str, Any]) -> dict[str, Any]:
    choice = image.get("choice", "")
    if image.get("random"):
        settings["header_image"] = "header.random"
        settings["header_image_data"] = "header.random"
    elif "defaultName" in image:
        settings["header_image"] = image.get("url", "")
        settings["header_image_data"] = image["defaultName"]
    else:
        settings["header_image"] = image.get("url", "")
        settings["header_image_data"] = dict(image)
    settings["choice"] = choice
    return settings

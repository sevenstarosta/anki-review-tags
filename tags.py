from __future__ import annotations

import html
import re
from typing import Any, Iterable, Mapping, Sequence

MESSAGE_PREFIX = "anki_review_tags:"

DEFAULT_CONFIG: dict[str, Any] = {
    "show_on_question": True,
    "show_on_answer": True,
    "show_in_preview": True,
    "leaf_tag_only": True,
    "replace_underscores_and_hyphens": True,
    "ignored_tags": [],
    "ignore_subtags": True,
}

_SAFE_UNQUOTED_TAG_RE = re.compile(r"^[A-Za-z0-9_.:/-]+$")

_STYLES = """<style id="anki-review-tags-style">
#anki-review-tags.anki-review-tags {
    margin-top: 1.25em;
    padding-top: 0.75em;
    display: flex;
    flex-flow: row wrap;
    gap: 0.5em 0.85em;
    font-size: 0.85em;
}

#anki-review-tags .anki-review-tag {
    all: initial;
    background-color: #bd93f9;
    border-radius: 0.75em;
    border: 1px solid transparent;
    color: #1d2e2d;
    display: inline-block;
    font-size: 1em;
    font-family: arial, sans-serif;
    font-weight: 575;
    line-height: 1.2;
    padding: 0.4em 0.65em;
    transition: all 0.5s;
    word-break: break-word;
    user-select: none;
}

#anki-review-tags .anki-review-tag:hover {
    background-color: #bd93f9;
    border: 1px solid #bd93f9;
    color: #6272a4;
    cursor: pointer;
}

#anki-review-tags .anki-review-tag:focus-visible {
    outline: 2px solid #bd93f9;
    outline-offset: 2px;
}
</style>"""

_SCRIPT = f"""<script>
if (!window.__ankiReviewTagsClick) {{
    window.__ankiReviewTagsClick = function (el) {{
        var tag = el && el.getAttribute("data-tag");
        if (tag && typeof pycmd === "function") {{
            pycmd("{MESSAGE_PREFIX}" + tag);
        }}
    }};
}}
</script>"""


def merge_config(user_config: Mapping[str, Any] | None) -> dict[str, Any]:
    merged = dict(DEFAULT_CONFIG)
    if user_config:
        merged.update(user_config)
    return merged


def should_show_for_kind(kind: str, config: Mapping[str, Any]) -> bool:
    show_on_question = bool(config.get("show_on_question", True))
    show_on_answer = bool(config.get("show_on_answer", True))
    show_in_preview = bool(config.get("show_in_preview", True))

    if kind == "reviewQuestion":
        return show_on_question
    if kind == "reviewAnswer":
        return show_on_answer
    if kind == "previewQuestion":
        return show_in_preview and show_on_question
    if kind == "previewAnswer":
        return show_in_preview and show_on_answer
    return False


def _is_tag_ignored(
    tag_lower: str,
    ignored_lower: set[str],
    *,
    ignore_subtags: bool,
) -> bool:
    if tag_lower in ignored_lower:
        return True
    if not ignore_subtags:
        return False
    return any(tag_lower.startswith(f"{ignored}::") for ignored in ignored_lower)


def filter_tags(
    tags: Iterable[str],
    ignored_tags: Iterable[str] = (),
    *,
    ignore_subtags: bool = True,
) -> list[str]:
    ignored_lower = {
        tag.strip().lower()
        for tag in ignored_tags
        if isinstance(tag, str) and tag.strip()
    }
    seen_lower: set[str] = set()
    result: list[str] = []

    for raw_tag in tags:
        if not isinstance(raw_tag, str):
            continue
        tag = raw_tag.strip()
        if not tag:
            continue
        key = tag.lower()
        if key in seen_lower or _is_tag_ignored(
            key, ignored_lower, ignore_subtags=ignore_subtags
        ):
            continue
        seen_lower.add(key)
        result.append(tag)

    return result


def format_tag_label(
    tag: str,
    *,
    leaf_tag_only: bool = True,
    replace_underscores_and_hyphens: bool = True,
) -> str:
    label = tag
    if leaf_tag_only:
        segments = [seg for seg in tag.split("::") if seg]
        if segments:
            label = segments[-1]
    if replace_underscores_and_hyphens:
        label = label.replace("-", " ").replace("_", " ")
    return label


def format_tag_search(tag: str) -> str:
    tag = tag.strip()
    if _SAFE_UNQUOTED_TAG_RE.match(tag):
        return f"tag:{tag}"
    escaped = tag.replace("\\", "\\\\").replace('"', '\\"')
    return f'tag:"{escaped}"'


def render_tags_html(
    tags: Sequence[str],
    config: Mapping[str, Any] | None = None,
) -> str:
    cfg = merge_config(config)
    visible_tags = filter_tags(
        tags,
        cfg.get("ignored_tags", ()),
        ignore_subtags=bool(cfg.get("ignore_subtags", True)),
    )
    if not visible_tags:
        return ""

    leaf_only = bool(cfg.get("leaf_tag_only", True))
    replace_seps = bool(cfg.get("replace_underscores_and_hyphens", True))

    buttons: list[str] = []
    for tag in visible_tags:
        label = format_tag_label(
            tag,
            leaf_tag_only=leaf_only,
            replace_underscores_and_hyphens=replace_seps,
        )
        escaped_tag = html.escape(tag, quote=True)
        escaped_label = html.escape(label, quote=False)
        buttons.append(
            f'<button type="button" class="anki-review-tag" '
            f'data-tag="{escaped_tag}" title="{escaped_tag}" '
            f'onclick="window.__ankiReviewTagsClick(this)">'
            f"{escaped_label}</button>"
        )

    buttons_html = "".join(buttons)
    return (
        f"{_STYLES}\n"
        f'<div id="anki-review-tags" class="anki-review-tags" '
        f'role="navigation" aria-label="Note tags">{buttons_html}</div>\n'
        f"{_SCRIPT}"
    )

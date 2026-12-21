from __future__ import annotations

from typing import Any

from anki.cards import Card
from aqt import dialogs, gui_hooks, mw

from .tags import (
    MESSAGE_PREFIX,
    format_tag_search,
    merge_config,
    render_tags_html,
    should_show_for_kind,
)


def _get_config() -> dict[str, Any]:
    if mw is None or mw.addonManager is None:
        return merge_config(None)
    return merge_config(mw.addonManager.getConfig(__name__))


def _on_card_will_show(text: str, card: Card, kind: str) -> str:
    config = _get_config()
    if not should_show_for_kind(kind, config):
        return text

    note = card.note()
    if not note.tags:
        return text

    tags_html = render_tags_html(note.tags, config)
    if not tags_html:
        return text

    return f"{text}\n{tags_html}"


def _open_browser_for_tag(tag: str) -> None:
    if mw is None or not tag.strip():
        return

    query = format_tag_search(tag)
    browser = dialogs.open("Browser", mw)
    if browser is None:
        return

    if hasattr(browser, "search_for"):
        browser.search_for(query)
    else:
        browser.form.searchEdit.lineEdit().setText(query)
        browser.onSearchActivated()

    browser.activateWindow()
    browser.raise_()


def _on_js_message(
    handled: tuple[bool, Any],
    message: str,
    context: Any,
) -> tuple[bool, Any]:
    if handled[0] or not isinstance(message, str):
        return handled
    if not message.startswith(MESSAGE_PREFIX):
        return handled

    tag = message[len(MESSAGE_PREFIX) :]
    _open_browser_for_tag(tag)
    return (True, None)


def _register_hooks() -> None:
    gui_hooks.card_will_show.append(_on_card_will_show)
    gui_hooks.webview_did_receive_js_message.append(_on_js_message)


_register_hooks()

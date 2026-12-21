from __future__ import annotations

import importlib
import sys
import types
import unittest
from unittest.mock import MagicMock

import tags


class TestTagsFormatting(unittest.TestCase):
    def test_should_show_for_kind_defaults(self) -> None:
        cfg = tags.merge_config(None)
        self.assertTrue(tags.should_show_for_kind("reviewQuestion", cfg))
        self.assertTrue(tags.should_show_for_kind("reviewAnswer", cfg))
        self.assertTrue(tags.should_show_for_kind("previewQuestion", cfg))
        self.assertTrue(tags.should_show_for_kind("previewAnswer", cfg))
        self.assertFalse(tags.should_show_for_kind("clayoutQuestion", cfg))
        self.assertFalse(tags.should_show_for_kind("clayoutAnswer", cfg))

    def test_should_show_for_kind_toggles(self) -> None:
        cfg = tags.merge_config(
            {
                "show_on_question": False,
                "show_on_answer": True,
                "show_in_preview": False,
            }
        )
        self.assertFalse(tags.should_show_for_kind("reviewQuestion", cfg))
        self.assertTrue(tags.should_show_for_kind("reviewAnswer", cfg))
        self.assertFalse(tags.should_show_for_kind("previewQuestion", cfg))
        self.assertFalse(tags.should_show_for_kind("previewAnswer", cfg))

    def test_filter_tags_dedup_and_ignore(self) -> None:
        result = tags.filter_tags(
            ["  ", "Science::Bio", "leech", "science::bio", "Marked", "History"],
            ignored_tags=["LEECH", "marked"],
        )
        self.assertEqual(result, ["Science::Bio", "History"])

    def test_filter_tags_ignore_subtags_enabled(self) -> None:
        input_tags = [
            "Flagged",
            "Flagged::multilingual",
            "flagged::multilingual::spanish",
            "Flagged2",
            "Other::Flagged",
            "Keep",
        ]
        result = tags.filter_tags(
            input_tags,
            ignored_tags=["Flagged"],
            ignore_subtags=True,
        )
        self.assertEqual(result, ["Flagged2", "Other::Flagged", "Keep"])

    def test_filter_tags_ignore_subtags_disabled(self) -> None:
        input_tags = [
            "Flagged",
            "Flagged::multilingual",
            "flagged::multilingual::spanish",
            "Keep",
        ]
        result = tags.filter_tags(
            input_tags,
            ignored_tags=["Flagged"],
            ignore_subtags=False,
        )
        self.assertEqual(
            result,
            ["Flagged::multilingual", "flagged::multilingual::spanish", "Keep"],
        )

    def test_render_tags_html_respects_ignore_subtags(self) -> None:
        self.assertEqual(
            tags.render_tags_html(
                ["Flagged", "Flagged::multilingual"],
                {"ignored_tags": ["Flagged"], "ignore_subtags": True},
            ),
            "",
        )
        rendered = tags.render_tags_html(
            ["Flagged", "Flagged::multilingual"],
            {"ignored_tags": ["Flagged"], "ignore_subtags": False},
        )
        self.assertNotIn('data-tag="Flagged"', rendered)
        self.assertIn('data-tag="Flagged::multilingual"', rendered)

    def test_format_tag_label_leaf_and_separators(self) -> None:
        self.assertEqual(
            tags.format_tag_label("CS::data_structures::red-black_tree"),
            "red black tree",
        )
        self.assertEqual(
            tags.format_tag_label(
                "CS::data_structures::red-black_tree",
                leaf_tag_only=False,
            ),
            "CS::data structures::red black tree",
        )
        self.assertEqual(
            tags.format_tag_label(
                "CS::red-black_tree",
                replace_underscores_and_hyphens=False,
            ),
            "red-black_tree",
        )
        self.assertEqual(tags.format_tag_label("::::"), "::::")

    def test_format_tag_search(self) -> None:
        self.assertEqual(
            tags.format_tag_search("science::biology_101"),
            "tag:science::biology_101",
        )
        self.assertEqual(
            tags.format_tag_search('weird(tag)"name\\x'),
            'tag:"weird(tag)\\"name\\\\x"',
        )
        self.assertEqual(
            tags.format_tag_search("star*tag"),
            'tag:"star*tag"',
        )

    def test_render_tags_html_empty(self) -> None:
        self.assertEqual(tags.render_tags_html([]), "")
        self.assertEqual(
            tags.render_tags_html(["leech"], {"ignored_tags": ["leech"]}),
            "",
        )

    def test_render_tags_html_escaping_and_structure(self) -> None:
        rendered = tags.render_tags_html(
            ["parent::child_tag", 'a"b<c>&d'],
        )
        self.assertIn('id="anki-review-tags"', rendered)
        self.assertIn('data-tag="parent::child_tag"', rendered)
        self.assertIn('title="parent::child_tag"', rendered)
        self.assertIn(">child tag</button>", rendered)
        self.assertIn('data-tag="a&quot;b&lt;c&gt;&amp;d"', rendered)
        self.assertIn(">a\"b&lt;c&gt;&amp;d</button>", rendered)
        self.assertIn(tags.MESSAGE_PREFIX, rendered)


class TestAddonHooks(unittest.TestCase):
    def setUp(self) -> None:
        self._saved_modules = {
            name: sys.modules.get(name)
            for name in ("anki", "anki.cards", "aqt", "anki_review_tags", "anki_review_tags.tags")
        }

        anki_mod = types.ModuleType("anki")
        anki_cards_mod = types.ModuleType("anki.cards")
        anki_cards_mod.Card = object  # type: ignore[attr-defined]

        aqt_mod = types.ModuleType("aqt")
        self.dialogs_mock = MagicMock()
        self.mw_mock = MagicMock()
        self.mw_mock.addonManager.getConfig.return_value = None

        self.card_hooks: list = []
        self.js_hooks: list = []
        gui_hooks_mock = types.SimpleNamespace(
            card_will_show=self.card_hooks,
            webview_did_receive_js_message=self.js_hooks,
        )

        aqt_mod.dialogs = self.dialogs_mock  # type: ignore[attr-defined]
        aqt_mod.gui_hooks = gui_hooks_mock  # type: ignore[attr-defined]
        aqt_mod.mw = self.mw_mock  # type: ignore[attr-defined]

        sys.modules["anki"] = anki_mod
        sys.modules["anki.cards"] = anki_cards_mod
        sys.modules["aqt"] = aqt_mod

        # Import project package as anki_review_tags
        pkg_spec = importlib.util.spec_from_file_location(
            "anki_review_tags",
            "__init__.py",
            submodule_search_locations=["."],
        )
        assert pkg_spec is not None and pkg_spec.loader is not None
        pkg_mod = importlib.util.module_from_spec(pkg_spec)
        sys.modules["anki_review_tags"] = pkg_mod
        pkg_spec.loader.exec_module(pkg_mod)
        self.addon = pkg_mod

    def tearDown(self) -> None:
        for name, mod in self._saved_modules.items():
            if mod is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = mod

    def test_hooks_registered(self) -> None:
        self.assertEqual(len(self.card_hooks), 1)
        self.assertEqual(len(self.js_hooks), 1)

    def test_card_will_show_appends_tags(self) -> None:
        card = MagicMock()
        card.note.return_value.tags = ["deck::my_tag"]

        result = self.card_hooks[0]("<div>Card</div>", card, "reviewAnswer")
        self.assertTrue(result.startswith("<div>Card</div>\n"))
        self.assertIn('data-tag="deck::my_tag"', result)
        self.assertIn(">my tag</button>", result)

    def test_card_will_show_skips_when_empty(self) -> None:
        card = MagicMock()
        card.note.return_value.tags = []
        self.assertEqual(
            self.card_hooks[0]("<div>Card</div>", card, "reviewAnswer"),
            "<div>Card</div>",
        )

    def test_js_message_opens_browser(self) -> None:
        browser = MagicMock()
        self.dialogs_mock.open.return_value = browser

        handled = self.js_hooks[0](
            (False, None),
            "anki_review_tags:deck::my_tag",
            object(),
        )
        self.assertEqual(handled, (True, None))
        self.dialogs_mock.open.assert_called_once_with("Browser", self.mw_mock)
        browser.search_for.assert_called_once_with("tag:deck::my_tag")
        browser.activateWindow.assert_called_once()
        browser.raise_.assert_called_once()

    def test_js_message_ignores_other_messages(self) -> None:
        handled = self.js_hooks[0]((False, None), "other_addon:foo", object())
        self.assertEqual(handled, (False, None))
        self.dialogs_mock.open.assert_not_called()


if __name__ == "__main__":
    unittest.main()

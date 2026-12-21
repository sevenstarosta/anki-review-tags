# anki-review-tags

Anki desktop add-on that injects clickable note tags at the bottom of the review screen. Clicking any tag opens the Anki Browser filtered to that tag (`tag:<clicked_tag>`).

## Features

- Displays note tags as pill-shaped buttons at the bottom of review cards (styled to match the Dracula-inspired `#bd93f9` pill tags).
- Clicking a tag opens (or focuses) the Anki Browser and searches for that exact full tag.
- Hovering a tag shows the full hierarchical tag name in a tooltip.
- Configurable via Anki's built-in add-on config (**Tools → Add-ons → Clickable Review Tags → Config**).
- No third-party dependencies.

## Installation (Local / Development)

Symlink or copy this repository into your Anki `addons21` folder, then restart Anki.

## Configuration

Edit via **Tools → Add-ons → Clickable Review Tags → Config** (defaults in [`config.json`](config.json)):

| Option | Default | Description |
| --- | --- | --- |
| `show_on_question` | `true` | Show tags on the question side during review |
| `show_on_answer` | `true` | Show tags on the answer side during review |
| `show_in_preview` | `true` | Show tags in the Card Browser Previewer |
| `leaf_tag_only` | `true` | Show only the last segment of hierarchical tags (`a::b::c` → `c`) |
| `replace_underscores_and_hyphens` | `true` | Replace `_` and `-` with spaces in displayed labels |
| `ignored_tags` | `[]` | Case-insensitive list of tags to hide |
| `ignore_subtags` | `true` | Also hide hierarchical subtags of `ignored_tags` (e.g. `Flagged` hides `Flagged::multilingual`) |

## Running Tests

```bash
python3 -m unittest discover -s tests -v
```

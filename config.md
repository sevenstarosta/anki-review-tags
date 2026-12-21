# Clickable Review Tags Configuration

- **`show_on_question`** (`true` / `false`): Show tags at the bottom of the question side during review.
- **`show_on_answer`** (`true` / `false`): Show tags at the bottom of the answer side during review.
- **`show_in_preview`** (`true` / `false`): Also show clickable tags in the Card Browser Previewer.
- **`leaf_tag_only`** (`true` / `false`): For hierarchical tags like `parent::child_tag`, display only the final segment (`child tag`) while still showing the full tag on hover and searching the full tag when clicked.
- **`replace_underscores_and_hyphens`** (`true` / `false`): Replace `_` and `-` with spaces in displayed tag labels.
- **`ignored_tags`** (list of strings): Case-insensitive list of tags to hide from the review screen (for example `["marked", "leech", "Flagged"]`).
- **`ignore_subtags`** (`true` / `false`): When `true`, entries in `ignored_tags` also hide all hierarchical subtags (for example ignoring `"Flagged"` also hides `"Flagged::multilingual"`). When `false`, only exact tag matches are hidden.

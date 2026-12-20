import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import update_readme as updater


def item(number, *, owner="metabrainz", author="iron-prog",
         merged="2026-12-18T12:00:00Z", updated="2026-12-18T12:00:00Z",
         title="Fix metadata handling"):
    return {
        "number": number,
        "repository_url": f"https://api.github.com/repos/{owner}/picard",
        "user": {"login": author},
        "pull_request": {"merged_at": merged},
        "closed_at": merged,
        "updated_at": updated,
        "title": title,
    }


def feature(*, merged=None, state="open", draft=False, private=False, user="iron-prog"):
    return {
        "user": {"login": user}, "base": {"repo": {"private": private}},
        "merged_at": merged, "state": state, "draft": draft,
    }


class UpdaterTests(unittest.TestCase):
    def test_featured_statuses(self):
        cases = [
            (feature(merged="2026-12-18", state="closed"), "Merged"),
            (feature(), "Open"),
            (feature(draft=True), "Draft"),
            (feature(state="closed"), "Closed (not merged)"),
        ]
        for response, expected in cases:
            with self.subTest(expected=expected):
                self.assertEqual(updater.featured_status(response, "iron-prog"), expected)

    def test_no_private_or_other_users_featured(self):
        for response in (feature(private=True), feature(user="other-user")):
            with self.subTest(response=response), self.assertRaises(ValueError):
                updater.featured_status(response, "iron-prog")

    def test_filter_authorship_self_owned_and_duplicates(self):
        real = item(1)
        self_owned = item(2, owner="iron-prog")
        other = item(3, author="another")
        self.assertEqual(
            list(updater.upstream_items([real, real, self_owned, other], "iron-prog", authored=True)),
            [real],
        )
        self.assertEqual(
            list(updater.upstream_items([real, other, other], "iron-prog", authored=False)),
            [other],
        )

    def test_search_pagination(self):
        first = {"incomplete_results": False, "items": [item(i) for i in range(1, 101)], "total_count": 101}
        second = {"incomplete_results": False, "items": [item(101)], "total_count": 101}
        with patch.object(updater, "request_json", side_effect=[first, second]) as api:
            rows = updater.search_prs("is:pr is:public is:merged author:iron-prog", all_pages=True)
        self.assertEqual(len(rows), 101)
        self.assertEqual(api.call_count, 2)
        self.assertEqual(api.call_args_list[1][0][1]["page"], 2)

    def test_search_refuses_unrestricted_or_incomplete_results(self):
        with self.assertRaises(ValueError):
            updater.search_prs("is:pr author:iron-prog")
        with patch.object(updater, "request_json", return_value={"incomplete_results": True}):
            with self.assertRaises(ValueError):
                updater.search_prs("is:pr is:public author:iron-prog")

    def test_block_preserves_surrounding_content_and_is_idempotent(self):
        original = "# Profile\n<!-- MERGED:START -->\nold\n<!-- MERGED:END -->\nKeep this.\n"
        updated = updater.update_block(original, "MERGED", "new")
        self.assertEqual(updated, original.replace("old", "new"))
        self.assertEqual(updater.update_block(updated, "MERGED", "new"), updated)

    def test_invalid_markers_rejected(self):
        for document in (
            "<!-- MERGED:START -->",
            "<!-- MERGED:END -->\n<!-- MERGED:START -->",
            "<!-- MERGED:START -->\n<!-- MERGED:START -->\n<!-- MERGED:END -->",
        ):
            with self.subTest(document=document), self.assertRaises(ValueError):
                updater.update_block(document, "MERGED", "new")

    def test_remote_markdown_titles_are_escaped(self):
        title = "[click](https://example.org) | <!-- MERGED:END -->"
        lines = updater.render_activity([item(1, title=title)], 1, "empty")
        self.assertNotIn("<!-- MERGED:END -->", lines)
        self.assertIn(r"\[click\]\(https://example.org\)", lines)
        self.assertIn(r"\|", lines)
        self.assertIn("https://github.com/metabrainz/picard/pull/1", lines)

    def test_activity_orders_by_merge_time_not_updated_time(self):
        older = item(1, merged="2026-12-01", updated="2026-12-20")
        newer = item(2, merged="2026-12-15", updated="2026-12-16")
        reviewed = item(3, author="other-user")
        with patch.object(updater, "search_prs", side_effect=[[older, newer], [reviewed]]):
            blocks = updater.activity_blocks({"username": "iron-prog", "recent_limit": 2, "review_limit": 1})
        self.assertLess(blocks["MERGED"].index("/pull/2"), blocks["MERGED"].index("/pull/1"))
        self.assertIn("/pull/3", blocks["REVIEWS"])

    def test_refresh_failure_preserves_existing_readme(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            readme = root / "README.md"
            readme.write_text("Do not overwrite this.", encoding="utf-8")
            (root / "featured-work.json").write_text(
                json.dumps({"username": "iron-prog", "recent_limit": 6, "review_limit": 4, "featured": []}),
                encoding="utf-8",
            )
            with patch.object(updater, "activity_blocks", side_effect=ValueError("API failed")):
                with self.assertRaises(ValueError):
                    updater.refresh(root)
            self.assertEqual(readme.read_text(encoding="utf-8"), "Do not overwrite this.")

    def test_full_refresh_and_no_unnecessary_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for filename in ("README.md", "featured-work.json"):
                (root / filename).write_bytes((updater.ROOT / filename).read_bytes())
            with patch.object(updater, "request_json", return_value=feature(merged="2026-12-20", state="closed")), \
                    patch.object(updater, "search_prs", side_effect=lambda query, **kw: (
                        [item(123, author="other")] if "reviewed-by" in query else [item(456)]
                    )):
                self.assertTrue(updater.refresh(root))
                output = (root / "README.md").read_text(encoding="utf-8")
                self.assertIn("| Merged |", output)
                self.assertIn("/pull/456", output)
                self.assertIn("/pull/123", output)
                self.assertIn("## Currently exploring", output)
                self.assertFalse(updater.refresh(root))


if __name__ == "__main__":
    unittest.main()

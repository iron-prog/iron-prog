"""Refresh only generated blocks in a public GitHub profile README."""

from __future__ import annotations

import html
import json
import os
import re
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
API = "https://api.github.com"
REPO_RE = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")


def request_json(path, params=None):
    url = API + path + ("?" + urlencode(params) if params else "")
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "iron-prog-profile-readme",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    with urlopen(Request(url, headers=headers), timeout=30) as response:
        return json.load(response)


def search_prs(query, *, all_pages=False):
    """Search public PRs; fail rather than publish incomplete API results."""
    if "is:public" not in query.split() or "is:pr" not in query.split():
        raise ValueError("Search must be restricted to public pull requests")
    results = []
    for page in range(1, 11 if all_pages else 2):
        response = request_json(
            "/search/issues",
            {
                "q": query,
                "sort": "updated",
                "order": "desc",
                "per_page": 100,
                "page": page,
            },
        )
        if response.get("incomplete_results") is not False:
            raise ValueError("GitHub returned incomplete search results")
        results.extend(response["items"])
        if len(results) >= min(response["total_count"], 1000):
            break
    return results


def repo_and_number(item):
    prefix = API + "/repos/"
    raw = item["repository_url"]
    if not raw.startswith(prefix):
        raise ValueError("Unexpected GitHub repository URL")
    repo = raw.removeprefix(prefix)
    if not REPO_RE.fullmatch(repo):
        raise ValueError("Invalid repository name")
    number = item["number"]
    if type(number) is not int or number < 1:
        raise ValueError("Invalid pull request number")
    return repo, number


def safe_text(value):
    """Keep remote titles and authored text literal in generated Markdown."""
    value = " ".join(str(value).split())
    value = html.escape(value, quote=False)
    return re.sub(r"([\\\[\]()|*`_~])", r"\\\1", value)


def pr_url(repo, number):
    if not REPO_RE.fullmatch(repo) or type(number) is not int or number < 1:
        raise ValueError("Invalid featured pull request")
    return f"https://github.com/{repo}/pull/{number}"


def featured_status(pr, username):
    if pr["user"]["login"].casefold() != username.casefold():
        raise ValueError("Featured PR is not authored by the profile owner")
    if pr["base"]["repo"]["private"] is not False:
        raise ValueError("Refusing to publish a non-public pull request")
    if pr.get("merged_at"):
        return "Merged"
    if pr["state"] == "open":
        return "Draft" if pr.get("draft") else "Open"
    if pr["state"] == "closed":
        return "Closed (not merged)"
    raise ValueError("Unexpected pull request state")


def featured_block(config):
    rows = ["| Contribution | Engineering focus | Status |", "| --- | --- | --- |"]
    for entry in config["featured"]:
        repo, number = entry["repo"], entry["number"]
        url = pr_url(repo, number)
        pr = request_json(f"/repos/{repo}/pulls/{number}")
        status = featured_status(pr, config["username"])
        rows.append(
            f"| [{safe_text(entry['label'])}]({url}) | "
            f"{safe_text(entry['focus'])} | {status} |"
        )
    return "\n".join(rows)


def upstream_items(items, username, *, authored):
    """Filter self-owned repositories and distinguish authorship from reviews."""
    seen = set()
    for item in items:
        if "pull_request" not in item or not item.get("user"):
            continue
        repo, number = repo_and_number(item)
        owner = repo.split("/", 1)[0]
        if owner.casefold() == username.casefold():
            continue
        own_pr = item["user"]["login"].casefold() == username.casefold()
        if own_pr != authored:
            continue
        key = (repo.casefold(), number)
        if key in seen:
            continue
        seen.add(key)
        yield item


def merged_timestamp(item):
    # The search result may omit merged_at; merged PRs close when merged.
    return item["pull_request"].get("merged_at") or item.get("closed_at") or ""


def render_activity(items, limit, empty_message):
    lines = []
    for item in items[:limit]:
        repo, number = repo_and_number(item)
        title = safe_text(item["title"])
        lines.append(f"- [{title}]({pr_url(repo, number)}) — {safe_text(repo)} #{number}")
    return "\n".join(lines) if lines else empty_message


def activity_blocks(config):
    username = config["username"]
    if not re.fullmatch(r"[A-Za-z0-9-]+", username):
        raise ValueError("Invalid GitHub username")
    merged = list(
        upstream_items(
            search_prs(f"is:pr is:public is:merged author:{username}", all_pages=True),
            username,
            authored=True,
        )
    )
    merged.sort(key=merged_timestamp, reverse=True)

    reviewed = list(
        upstream_items(
            search_prs(f"is:pr is:public reviewed-by:{username} -author:{username}"),
            username,
            authored=False,
        )
    )
    reviewed.sort(key=lambda pr: pr["updated_at"], reverse=True)
    return {
        "MERGED": render_activity(
            merged, config["recent_limit"], "No public upstream merged PRs found."
        ),
        "REVIEWS": render_activity(
            reviewed, config["review_limit"], "No public upstream reviews found."
        ),
    }


def update_block(readme, name, content):
    start = f"<!-- {name}:START -->"
    end = f"<!-- {name}:END -->"
    if readme.count(start) != 1 or readme.count(end) != 1:
        raise ValueError(f"Expected exactly one pair of {name} markers")
    before, rest = readme.split(start, 1)
    if end not in rest:
        raise ValueError(f"Reversed {name} markers")
    _, after = rest.split(end, 1)
    return f"{before}{start}\n{content}\n{end}{after}"


def refresh(root=ROOT):
    path = root / "README.md"
    original = path.read_text(encoding="utf-8")
    config = json.loads((root / "featured-work.json").read_text(encoding="utf-8"))
    for key in ("recent_limit", "review_limit"):
        if type(config[key]) is not int or not 1 <= config[key] <= 20:
            raise ValueError(f"{key} must be an integer between 1 and 20")
    # Collect all API results before writing. Failures preserve the old README.
    blocks = {"FEATURED": featured_block(config), **activity_blocks(config)}
    updated = original
    for name, content in blocks.items():
        updated = update_block(updated, name, content)
    if updated == original:
        return False
    temp = path.with_name("README.md.tmp")
    temp.write_text(updated, encoding="utf-8")
    temp.replace(path)
    return True


def main():
    try:
        changed = refresh()
    except (HTTPError, URLError, TimeoutError, OSError, ValueError, KeyError, TypeError) as exc:
        print(f"README refresh failed: {exc}", file=sys.stderr)
        return 1
    print("README updated." if changed else "README already up to date.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Build the static release notes page from the public app feed."""

import argparse
from datetime import date
from html import escape
import json
from pathlib import Path
from string import Template


ROOT = Path(__file__).resolve().parents[1]


def read_releases(feed):
    if not isinstance(feed, dict) or type(feed.get("schemaVersion")) is not int:
        raise ValueError("Expected schemaVersion 1 and a releases array.")
    releases = feed.get("releases")
    if feed["schemaVersion"] != 1 or not isinstance(releases, list):
        raise ValueError("Expected schemaVersion 1 and a releases array.")

    dated_releases = []
    for index, release in enumerate(releases):
        try:
            release_date = date.fromisoformat(release["date"])
            if release_date.isoformat() != release["date"]:
                raise ValueError("Use YYYY-MM-DD for release dates.")
            dated_releases.append((release_date, render_release(release, release_date)))
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError(f"Invalid releases[{index}]: {error}") from error
    return sorted(dated_releases, key=lambda release: release[0], reverse=True)


def render_text(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Expected nonempty text for each version, section title, and note.")
    return escape(value)


def render_release(release, release_date):
    version = render_text(release["version"])
    sections = release["sections"]
    if not isinstance(sections, list) or not sections:
        raise ValueError("Expected at least one release section.")

    lines = [
        '      <article class="release document-row">',
        "        <header>",
        f"          <h2>{version}</h2>",
        f'          <time class="release-date" datetime="{release_date.isoformat()}">'
        f'{release_date:%B} {release_date.day}, {release_date.year}</time>',
        "        </header>",
        "        <div>",
    ]
    for section in sections:
        title = render_text(section["title"])
        items = section["items"]
        if not isinstance(items, list) or not items:
            raise ValueError("Expected at least one note per release section.")
        lines.extend(["          <section>", f"            <h3>{title}</h3>", "            <ul>"])
        lines.extend(f"              <li>{render_text(item)}</li>" for item in items)
        lines.extend(["            </ul>", "          </section>"])
    lines.extend(["        </div>", "      </article>"])
    return "\n".join(lines)


def build_page():
    releases = read_releases(json.loads((ROOT / "release.json").read_text(encoding="utf-8")))
    if releases:
        latest_date = releases[0][0]
        content = "\n".join([
            f'    <p class="release-updated">Updated {latest_date:%B %Y}</p>',
            '    <div class="document-sections">',
            *(article for _, article in releases),
            "    </div>",
        ])
    else:
        content = '    <p class="release-status">No release notes yet.</p>'

    template = (ROOT / "scripts/release-notes.html").read_text(encoding="utf-8")
    return Template(template).substitute(release_content=content)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check that the saved page is up to date.")
    args = parser.parse_args()
    output = ROOT / "release-notes/index.html"
    try:
        page = build_page()
        if args.check:
            if not output.exists() or output.read_text(encoding="utf-8") != page:
                parser.exit(1, "Release notes are out of date. Run python3 scripts/build_release_notes.py.\n")
        else:
            output.write_text(page, encoding="utf-8")
    except (OSError, ValueError) as error:
        parser.exit(1, f"Could not build release notes: {error}\n")


if __name__ == "__main__":
    main()

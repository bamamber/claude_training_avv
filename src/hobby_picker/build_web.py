"""Rebuild the hobby data embedded in web/index.html from hobbies.csv.

Usage (from the project root):
    python -m hobby_picker.build_web           # rewrite index.html
    python -m hobby_picker.build_web --check   # exit 1 if index.html is out of date
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from hobby_picker.logic import DEFAULT_CSV, load_hobbies

DEFAULT_HTML = Path(__file__).with_name("web") / "index.html"

_DATA_BLOCK = re.compile(
    r'(<script id="hobbies-data" type="application/json">)(.*?)(</script>)', re.DOTALL
)


def render_json(hobbies: list[dict[str, str]]) -> str:
    """One hobby per line, safe to embed inside a <script> element."""
    rows = ",\n".join("  " + json.dumps(h, ensure_ascii=False) for h in hobbies)
    return ("\n[\n" + rows + "\n]\n").replace("</", "<\\/")


def build_html(html: str, hobbies: list[dict[str, str]]) -> str:
    """Return `html` with the embedded hobby data replaced by `hobbies`."""
    if not _DATA_BLOCK.search(html):
        raise ValueError('No <script id="hobbies-data" type="application/json"> block found')
    data = render_json(hobbies)
    return _DATA_BLOCK.sub(lambda m: m.group(1) + data + m.group(3), html, count=1)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Rebuild web/index.html from hobbies.csv")
    parser.add_argument("--check", action="store_true", help="only check, do not write")
    args = parser.parse_args(argv)

    current = DEFAULT_HTML.read_text(encoding="utf-8")
    updated = build_html(current, load_hobbies(DEFAULT_CSV))

    if args.check:
        if updated != current:
            print(f"{DEFAULT_HTML} is out of date; run: python -m hobby_picker.build_web")
            return 1
        print("index.html is up to date.")
        return 0

    if updated == current:
        print("index.html was already up to date.")
    else:
        DEFAULT_HTML.write_text(updated, encoding="utf-8")
        print(f"Rebuilt {DEFAULT_HTML}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

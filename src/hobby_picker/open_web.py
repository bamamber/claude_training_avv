"""Open the hobby web page in the default browser."""

from __future__ import annotations

import webbrowser

from hobby_picker.build_web import DEFAULT_HTML


def main() -> None:
    if not DEFAULT_HTML.exists():
        raise SystemExit(f"Web page not found: {DEFAULT_HTML}")
    url = DEFAULT_HTML.resolve().as_uri()
    print(f"Opening {url}")
    webbrowser.open(url)


if __name__ == "__main__":
    main()

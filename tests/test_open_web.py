from unittest.mock import patch

from hobby_picker.build_web import DEFAULT_HTML
from hobby_picker.open_web import main


def test_opens_page_in_browser(capsys):
    with patch("hobby_picker.open_web.webbrowser.open") as opener:
        main()
    url = opener.call_args.args[0]
    assert url.startswith("file:///")
    assert url.endswith("/web/index.html")
    assert DEFAULT_HTML.exists()

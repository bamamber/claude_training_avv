import json
import re

import pytest

from hobby_picker.build_web import DEFAULT_HTML, build_html, main, render_json
from hobby_picker.logic import load_hobbies

PAGE = (
    "<html><body>\n"
    '<script id="hobbies-data" type="application/json">\n[]\n</script>\n'
    "<script>var other = 1;</script>\n</body></html>"
)


def _embedded(html):
    block = re.search(r'type="application/json">(.*?)</script>', html, re.DOTALL)
    return json.loads(block.group(1))


def test_build_html_replaces_data_and_keeps_rest():
    hobbies = [{"hobby": "Tekenen", "kosten": "laag"}]
    out = build_html(PAGE, hobbies)
    assert _embedded(out) == hobbies
    assert "<script>var other = 1;</script>" in out
    assert out.startswith("<html><body>")


def test_build_html_is_idempotent():
    hobbies = load_hobbies()
    once = build_html(PAGE, hobbies)
    assert build_html(once, hobbies) == once


def test_build_html_overwrites_stale_data():
    stale = build_html(PAGE, [{"hobby": "Oud"}])
    fresh = build_html(stale, [{"hobby": "Nieuw"}])
    assert _embedded(fresh) == [{"hobby": "Nieuw"}]


def test_build_html_without_block_raises():
    with pytest.raises(ValueError):
        build_html("<html></html>", [])


def test_script_closing_tag_in_data_is_escaped():
    hobbies = [{"hobby": "x</script><b>"}]
    out = build_html(PAGE, hobbies)
    assert out.count("</script>") == 2  # only the two real closing tags
    assert _embedded(out) == hobbies


def test_render_json_keeps_non_ascii():
    assert "Skiën" in render_json([{"hobby": "Skiën"}])


def test_committed_page_is_up_to_date():
    current = DEFAULT_HTML.read_text(encoding="utf-8")
    assert build_html(current, load_hobbies()) == current


def test_check_flag_passes_when_up_to_date(capsys):
    assert main(["--check"]) == 0
    assert "up to date" in capsys.readouterr().out

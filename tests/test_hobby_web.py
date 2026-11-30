import json
import random
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from hobby_picker.logic import QUESTIONS, load_hobbies, score

INDEX_HTML = Path(__file__).parents[1] / "src" / "hobby_picker" / "web" / "index.html"


@pytest.fixture(scope="module")
def html():
    return INDEX_HTML.read_text(encoding="utf-8")


def test_embedded_data_matches_csv(html):
    match = re.search(
        r'<script id="hobbies-data" type="application/json">(.*?)</script>', html, re.DOTALL
    )
    assert match, "embedded hobby data not found in index.html"
    assert json.loads(match.group(1)) == load_hobbies()


def test_page_has_title_and_navigation_buttons(html):
    assert "<title>Get a hobby</title>" in html
    assert "Volgende" in html
    assert "Vorige" in html


def test_web_questions_match_python_questions(html):
    for q in QUESTIONS:
        assert q.text in html
        assert f'key: "{q.key}"' in html


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_js_scoring_matches_python(html, tmp_path):
    """Run the page's scoring code in node and compare it with logic.score for many answer sets."""
    start = html.index("const ANY")
    end = html.index("// --- tiny DOM helper")
    js_logic = html[start:end]

    hobbies = load_hobbies()
    # The full answer space is millions of combinations, so use a fixed random sample.
    rng = random.Random(0)
    answer_sets = [{q.key: rng.choice(q.options) for q in QUESTIONS} for _ in range(400)]
    expected = [[score(h, a) for h in hobbies] for a in answer_sets]

    script = tmp_path / "check.js"
    script.write_text(
        js_logic
        + f"""
const hobbies = {json.dumps(hobbies)};
const answerSets = {json.dumps(answer_sets)};
console.log(JSON.stringify(answerSets.map(a => hobbies.map(h => score(h, a)))));
""",
        encoding="utf-8",
    )
    out = subprocess.run(["node", str(script)], capture_output=True, text=True, check=True)
    assert json.loads(out.stdout) == expected

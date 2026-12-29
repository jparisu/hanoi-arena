"""Static checks on the shipped web assets, and on the archive the page downloads.

The browser code is driven for real in ``test_web_boot.py``. These checks cover what
is visible from the text alone: ids, scripts, navigation, and the names shared
between JavaScript and Python.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest
import webglue
from scripts import build_web

from hanoiarena.evaluation import RESULTS
from hanoiarena.levels import START_MODES

WEB = Path(__file__).resolve().parent.parent / "web"
SCREENS = ("menu", "game", "scoreboard", "about")
SCRIPTS = ("core", "play", "scoreboard", "main")

SHELL = (WEB / "index.html").read_text(encoding="utf-8")
#: The shell plus every screen partial.
HTML = "\n".join(
    [SHELL, *(p.read_text(encoding="utf-8") for p in sorted((WEB / "screens").glob("*.html")))]
)
JS = {p.stem: p.read_text(encoding="utf-8") for p in sorted((WEB / "js").glob("*.js"))}
APP_JS = "\n".join(JS.values())
BOOT_JS = (WEB / "pyodide-bootstrap.js").read_text(encoding="utf-8")

#: Every ``id="..."`` in the page, in document order.
IDS = re.findall(r'\bid="([^"]+)"', HTML)


# --------------------------------------------------------------------------- #
# Markup and scripts                                                          #
# --------------------------------------------------------------------------- #

def test_the_screens_are_the_expected_ones():
    assert {p.stem for p in (WEB / "screens").glob("*.html")} == set(SCREENS)
    listed = re.search(r"const SCREENS = \[(.*?)\]", JS["main"])
    assert listed and re.findall(r'"(\w+)"', listed[1]) == list(SCREENS)


def test_index_loads_every_script_in_order():
    """core defines the helpers, so it goes first; main boots, so it goes last."""
    assert set(JS) == set(SCRIPTS)
    assert re.findall(r'"js/(\w+)\.js"', SHELL) == list(SCRIPTS)


def test_an_update_never_mixes_old_and_new_files():
    """A browser may keep an old script and run it with a new screen, which breaks the
    page until the cache expires. So nothing of this site has a fixed address."""
    assert not re.findall(r'<script[^>]*\bsrc=|<link[^>]*rel="stylesheet"', SHELL)
    assert SHELL.count("fresh(") == 2, "every script and the styles must go through fresh()"
    fetched = re.findall(r"fetch\([^)]*\)", APP_JS + BOOT_JS)
    assert len(fetched) == 3 and all('cache: "no-store"' in call for call in fetched), fetched


def test_no_duplicate_ids():
    """Two elements sharing an id makes getElementById silently pick the first."""
    assert sorted(IDS) == sorted(set(IDS))


def test_every_lookup_resolves_to_an_element():
    """A `$("typo")` returns null and the first property access throws."""
    missing = set(re.findall(r'\$\("([^"]+)"\)', APP_JS)) - set(IDS)
    assert not missing, f"ids that do not exist: {sorted(missing)}"


def test_every_screen_can_be_reached():
    screens = {i.removeprefix("screen-") for i in IDS if i.startswith("screen-")}
    assert set(re.findall(r'data-nav="([^"]+)"', HTML)) == screens == set(SCREENS)


def test_every_label_points_to_a_field():
    assert set(re.findall(r'<label for="([^"]+)"', HTML)) <= set(IDS)


def test_text_from_outside_never_becomes_html():
    """Bot names, notes and links reach the page as text. Only the screens, which
    are files of this repository, are inserted as HTML."""
    unsafe = re.findall(r".*(?:innerHTML|outerHTML|insertAdjacentHTML|document\.write).*", APP_JS)
    assert [line.strip() for line in unsafe] == ['host.innerHTML = parts.join("\\n");']


# --------------------------------------------------------------------------- #
# Names shared with Python                                                    #
# --------------------------------------------------------------------------- #

def test_the_page_calls_only_what_the_bridge_exposes():
    used = set(re.findall(r"window\.HANOI\.(\w+)", APP_JS))
    exposed = set(re.findall(r"^    (\w+): \(", BOOT_JS, re.M))
    assert used and used <= exposed, f"not exposed: {sorted(used - exposed)}"


def test_the_bridge_calls_only_what_python_defines():
    source = (WEB / "webglue.py").read_text(encoding="utf-8")
    defined = set(re.findall(r"^@_as_json\ndef (\w+)", source, re.M))
    assert set(re.findall(r'call\("(\w+)"', BOOT_JS)) == defined


@pytest.mark.parametrize(
    ("table", "values"),
    [("RESULT_TEXT", RESULTS), ("START_TEXT", (*START_MODES, webglue.START_POSITION))],
)
def test_every_value_of_python_has_a_text(table, values):
    block = re.search(rf"const {table} = \{{(.*?)\}}", JS["core"], re.S)
    assert block and re.findall(r'(\w+): "', block[1]) == list(values)


# --------------------------------------------------------------------------- #
# The build                                                                   #
# --------------------------------------------------------------------------- #

@pytest.fixture
def site(tmp_path, monkeypatch):
    """Redirect the build to a temporary folder, with no results yet."""
    shutil.copy2(WEB / "webglue.py", tmp_path)
    monkeypatch.setattr(build_web, "WEB", tmp_path)
    monkeypatch.setattr(build_web, "STAGE", tmp_path / "py")
    monkeypatch.setattr(build_web, "LEADERBOARD", tmp_path / "results.json")
    return tmp_path


def test_the_archive_works_where_there_are_no_processes(site):
    """Pyodide has no multiprocessing. The archive must start without it."""
    assert build_web.main() == 0
    assert not (site / "py").exists(), "the staging folder would be published"
    with zipfile.ZipFile(site / "py.zip") as archive:
        archive.extractall(site / "lib")
    code = (
        "import sys; sys.modules['_multiprocessing'] = None; sys.path.insert(0, sys.argv[1]); "
        "import webglue; print(webglue.init(sys.argv[1]), webglue.start_bot('recursive', 0))"
    )
    done = subprocess.run(
        [sys.executable, "-c", code, str(site / "lib")],
        capture_output=True, text=True, timeout=60, env={}, cwd=site,
    )
    assert done.returncode == 0, done.stderr
    assert '"failure": null' in done.stdout


def test_the_leaderboard_is_published_only_if_there_is_one(site):
    published = site / "leaderboard.json"
    build_web.LEADERBOARD.write_text("{}", encoding="utf-8")
    build_web.main()
    assert published.read_text(encoding="utf-8") == "{}"
    build_web.LEADERBOARD.unlink()
    build_web.main()
    assert not published.exists(), "an old copy must not outlive the results"

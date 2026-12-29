"""The parts of the GitHub workflows that would only fail after a merge."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest
import yaml

WORKFLOWS = Path(__file__).resolve().parents[1] / ".github" / "workflows"


def _load(name: str) -> dict:
    data = yaml.safe_load((WORKFLOWS / name).read_text(encoding="utf-8"))
    data["on"] = data.pop(True)  # YAML reads the key `on` as a boolean
    return data


@pytest.mark.parametrize("name", ["tests.yml", "docs.yml", "custom-players.yml"])
def test_required_checks_run_on_every_pull_request(name):
    """A required check that does not run blocks the merge forever."""
    triggers = _load(name)["on"]
    assert "pull_request" in triggers
    assert triggers["pull_request"] is None, "it must not be filtered"


def test_bots_never_run_with_write_access():
    workflow = _load("evaluation.yml")
    assert workflow["permissions"] == {"contents": "read"}
    assert "permissions" not in workflow["jobs"]["evaluate"]
    assert not any("checkout" in step.get("uses", "") for step in workflow["jobs"]["publish"]["steps"])


def test_publishing_the_scores(tmp_path):
    """The real script, on a local repository: the first run and the next ones."""
    script = _load("evaluation.yml")["jobs"]["publish"]["steps"][-1]["run"]
    remote = tmp_path / "remote.git"

    def git(*args: str) -> str:
        return subprocess.run(
            ["git", "-C", str(remote), *args], check=True, capture_output=True, text=True
        ).stdout

    subprocess.run(["git", "init", "--quiet", "--bare", str(remote)], check=True)
    for run in ("1", "2", "3"):
        folder = tmp_path / run
        folder.mkdir()
        (folder / "leaderboard.json").write_text(run, encoding="utf-8")
        subprocess.run(
            ["bash", "-e", "-c", script], cwd=folder, check=True,
            env={"PATH": "/usr/local/bin:/usr/bin:/bin", "REMOTE": remote.as_uri(), "GITHUB_SHA": run},
        )
        assert git("show", "scores:leaderboard.json") == run
        assert git("rev-list", "--count", "scores").strip() == run

    assert git("ls-tree", "-r", "--name-only", "scores").split() == ["README.md", "leaderboard.json"]
    assert git("branch", "--format", "%(refname:short)").split() == ["scores"]

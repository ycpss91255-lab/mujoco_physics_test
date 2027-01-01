import re
from pathlib import Path

DOC = Path(__file__).resolve().parents[2] / "doc"


def test_shared_guide_has_no_experiment_sections():
    guide = (DOC / "experiments/REPRODUCE.md").read_text()
    assert not re.search(r"^##[ \t]+#[0-9]+\b", guide, re.MULTILINE)


def test_experiment_guides_match_issue_numbers():
    guides = sorted((DOC / "reproduce").glob("*.md"))
    assert guides
    for path in guides:
        assert re.fullmatch(r"[1-9][0-9]*", path.stem), path
        assert path.read_text().startswith(f"# #{path.stem} "), path

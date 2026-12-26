"""Every relative link and #anchor in the repository's Markdown files resolves.

Anchors follow GitHub's heading slugs: lowercase, punctuation other than hyphens and
underscores dropped, each space a hyphen, repeated headings suffixed -1, -2, ...
Links inside code spans and fenced blocks, and http(s) and mailto links, are not checked.
Nor are links into the thesis notes, which stay untracked (owner, 2026-10-29: "(b)"), so that
a fresh clone such as CI's passes; a broken link into them goes unnoticed, locally too.
A page committed as it stands here fails on a link to a file git does not track (committed or
staged), even if the file exists here: a fresh clone lacks it (CI failed this way at 8211df9
while the local gate passed).

JUDGEMENT?: Untracked links — Claude, 2026-10-29: the owner's "(b)" said links whose target is
untracked; on a fresh clone a typo's target is untracked too, so only docs/thesis/ is skipped.
Skipping every untracked target would let any mistyped link pass in CI.

JUDGEMENT?: Untracked targets — Claude, 2026-11-02: only pages identical to HEAD are held to git's
files; holding every page would refuse each commit that adds a link with its new target. So a
page committed without its target passes until the next run, which then fails.
"""

import functools
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote

import pytest

ROOT = Path(__file__).resolve().parents[1]
FENCE = re.compile(r"^\s*(```|~~~)")
CODE_SPAN = re.compile(r"(`+)(?:(?!\1).)+?\1")
LINK = re.compile(r"!?\[(?:[^\[\]]|\[[^\]]*\])*\]\(\s*<?([^)\s>]*)>?(?:\s+\"[^\"]*\")?\s*\)")
REFERENCE = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*<?(\S+?)>?(?:\s|$)", re.M)
HEADING = re.compile(r"^\s{0,3}#{1,6}\s+(.*?)\s*#*\s*$")
HTML_ANCHOR = re.compile(r"<a\s+(?:name|id)=\"([^\"]+)\"")
PRIVATE = ROOT / "docs" / "thesis"


def git_paths(root: Path, *command: str) -> set[Path]:
    try:
        listed = subprocess.run(["git", *command], cwd=root, capture_output=True, text=True,
                                check=True).stdout.split("\0")
    except (OSError, subprocess.CalledProcessError):
        return set()
    return {root / name for name in listed if name}


def tracked_paths(root: Path = ROOT) -> tuple[set[Path], set[Path]]:
    """The files git tracks (committed or staged) and their folders; and the files that differ
    from HEAD here (edited, staged, deleted or added)."""
    files = git_paths(root, "ls-files", "-z", "--cached")
    changed = git_paths(root, "diff", "-z", "--name-only", "--no-renames", "HEAD")
    return files | {folder for file in files for folder in file.parents}, changed


TRACKED, CHANGED = tracked_paths()


def markdown_files() -> list[Path]:
    try:
        listed = subprocess.run(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard", "*.md"],
            cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
    except (OSError, subprocess.CalledProcessError):
        return []
    return sorted(ROOT / name for name in set(listed) if (ROOT / name).is_file())


def prose(text: str, spans: bool = False) -> list[str]:
    """The lines outside fenced code blocks; inline code spans removed unless spans."""
    lines, fenced = [], None
    for line in text.splitlines():
        fence = FENCE.match(line)
        if fence and (fenced is None or fence.group(1) == fenced):
            fenced = None if fenced else fence.group(1)
            continue
        if fenced is None:
            lines.append(line if spans else CODE_SPAN.sub("", line))
    return lines


def slug(heading: str) -> str:
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", heading)
    parts = re.split(r"(`+[^`]*`+)", text)  # HTML tags are dropped outside code spans only
    text = "".join(p.strip("`") if p.startswith("`") else re.sub(r"<[^>]+>", "", p) for p in parts)
    return re.sub(r"[^\w\- ]", "", text.strip().lower()).replace(" ", "-")


@functools.cache  # a few long pages are the target of most links
def anchors(path: Path) -> set[str]:
    found, seen = set(), {}
    text = path.read_text(encoding="utf-8")
    for line in prose(text, spans=True):
        heading = HEADING.match(line)
        if heading:
            base = slug(heading.group(1))
            count = seen.get(base, 0)
            seen[base] = count + 1
            found.add(base if count == 0 else f"{base}-{count}")
    found.update(HTML_ANCHOR.findall(text))
    return found


def broken_links(path: Path) -> list[str]:
    broken = []
    text = "\n".join(prose(path.read_text(encoding="utf-8")))  # link text may wrap
    targets = [m.group(1) for m in LINK.finditer(text)]
    targets += [m.group(1) for m in REFERENCE.finditer(text)]
    for target in targets:
        if not target or re.match(r"[a-z][a-z0-9+.-]*:", target, re.I):
            continue  # http(s), mailto and other schemes
        file_part, _, anchor = target.partition("#")
        file_part = unquote(file_part)
        if file_part.startswith("/"):
            resolved = (ROOT / file_part.lstrip("/")).resolve()
        else:
            resolved = (path.parent / file_part).resolve() if file_part else path
        if resolved.is_relative_to(PRIVATE) and not path.is_relative_to(PRIVATE):
            continue
        if not resolved.exists():
            broken.append(f"{target}: no such file")
        elif path in TRACKED and path not in CHANGED and resolved not in TRACKED:
            broken.append(f"{target}: not tracked by git, so a fresh clone (CI) lacks it")
        elif anchor and resolved.suffix == ".md" and unquote(anchor) not in anchors(resolved):
            broken.append(f"{target}: no such anchor")
    return broken


@pytest.mark.parametrize("path", markdown_files(), ids=lambda p: str(p.relative_to(ROOT)))
def test_links_resolve(path):
    assert broken_links(path) == []


def test_slugs_follow_github():
    assert slug("Benchmark harness b9 (2026-10-14, timer classification)") == (
        "benchmark-harness-b9-2026-10-14-timer-classification")
    assert slug("`llm_rules` and the [log](log.md): v1.2 – done") == (
        "llm_rules-and-the-log-v12--done")
    assert slug("Jobs in `runs/<job>` <em>now</em>") == "jobs-in-runsjob-now"


def test_links_into_the_thesis_notes_are_skipped_and_others_still_fail(tmp_path, monkeypatch):
    monkeypatch.setitem(globals(), "PRIVATE", tmp_path / "docs" / "thesis")
    page = tmp_path / "docs" / "page.md"
    page.parent.mkdir()
    page.write_text("[notes](thesis/proposal.md#q) and [a typo](thesi/proposal.md).\n")
    assert broken_links(page) == ["thesi/proposal.md: no such file"]


def test_wrapped_links_are_checked(tmp_path):
    page = tmp_path / "page.md"
    page.write_text("# Top\n\nSee the [visual report\nplan](missing.md#nope), [top](#top),\n"
                    "[a bad\nanchor](#gone) and [one line](also-missing.md).\n")
    assert broken_links(page) == ["missing.md#nope: no such file", "#gone: no such anchor",
                                  "also-missing.md: no such file"]


def test_a_committed_page_linking_to_an_untracked_file_fails(tmp_path, monkeypatch):
    root = tmp_path.resolve()
    page = root / "page.md"
    text = "# Top\n[kept](kept.md#top), [local](local.md), [top](#top).\n"
    page.write_text(text)
    (root / "kept.md").write_text("# Top\n")
    (root / "local.md").write_text("# Top\n")
    git = ["git", "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgSign=false",
           "-c", "user.name=Test", "-c", "user.email=test@example.invalid"]
    subprocess.run(git + ["init", "-q"], cwd=root, check=True)
    subprocess.run(git + ["add", "page.md", "kept.md"], cwd=root, check=True)
    subprocess.run(git + ["commit", "-q", "-m", "Pages"], cwd=root, check=True)

    def links():
        tracked, changed = tracked_paths(root)
        monkeypatch.setitem(globals(), "TRACKED", tracked)
        monkeypatch.setitem(globals(), "CHANGED", changed)
        return broken_links(page)

    assert links() == ["local.md: not tracked by git, so a fresh clone (CI) lacks it"]
    page.write_text(text + "An edit that may be committed with local.md.\n")
    assert links() == []
    page.write_text(text)
    subprocess.run(git + ["add", "local.md"], cwd=root, check=True)
    assert links() == []  # staged: the next commit adds it

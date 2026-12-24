"""Tests for pinning and fetching the Kubernetes docs snapshot.

The "remote" is a throwaway local git repo, so no test touches the network.
"""

import subprocess
from pathlib import Path

import pytest

from evalcorpus.fetch import (
    FetchError,
    Snapshot,
    SnapshotExistsError,
    fetch_snapshot,
    parse_snapshot,
)

BRANCH = "release-1.99"
REAL_SNAPSHOT = Path(__file__).parent.parent / "data" / "SNAPSHOT.md"


def git(repo: Path, *args: str) -> str:
    result = subprocess.run(
        [
            "git",
            "-c", "user.name=test",
            "-c", "user.email=test@example.com",
            "-c", "commit.gpgsign=false",
            *args,
        ],
        cwd=repo,
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def write(repo: Path, relpath: str, text: str) -> None:
    path = repo / relpath
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def commit_all(repo: Path, message: str) -> str:
    git(repo, "add", "-A")
    git(repo, "commit", "-m", message)
    return git(repo, "rev-parse", "HEAD")


def snapshot_md(path: Path, repo: str, branch: str, sha: str) -> Path:
    path.write_text(
        "# Corpus snapshot\n\n"
        "## Pin\n\n"
        "| Field       | Value |\n"
        "| ----------- | ----- |\n"
        f"| Repository  | {repo} |\n"
        f"| Branch      | `{branch}` |\n"
        f"| Commit SHA  | `{sha}` |\n"
        "| Commit date | 2026-12-16 |\n"
    )
    return path


@pytest.fixture
def remote(tmp_path: Path) -> tuple[Path, str]:
    """A local repo shaped like kubernetes/website, with one commit on a release branch."""
    repo = tmp_path / "remote"
    repo.mkdir()
    git(repo, "init", "-b", BRANCH)
    git(repo, "config", "uploadpack.allowAnySHA1InWant", "true")
    write(repo, "content/en/docs/concepts/a.md", "old text\n")
    write(repo, "content/en/examples/pod.yaml", "kind: Pod\n")
    write(repo, "content/en/includes/note.md", "a shared note\n")
    write(repo, "content/fr/docs/concepts/a.md", "texte francais\n")
    write(repo, "content/en/blog/post.md", "a blog post\n")
    write(repo, "layouts/index.html", "<html></html>\n")
    sha = commit_all(repo, "first")
    return repo, sha


# --- parse_snapshot -------------------------------------------------------


def test_parse_snapshot_reads_the_pin(tmp_path: Path) -> None:
    sha = "d443828423edf828d2ce50f05c2d394357c99bf9"
    md = snapshot_md(tmp_path / "SNAPSHOT.md", "https://example.com/repo", BRANCH, sha)

    assert parse_snapshot(md) == Snapshot(
        repo="https://example.com/repo", branch=BRANCH, sha=sha
    )


def test_parse_snapshot_rejects_a_missing_sha(tmp_path: Path) -> None:
    md = tmp_path / "SNAPSHOT.md"
    md.write_text("| Repository | https://example.com/repo |\n| Branch | `main` |\n")

    with pytest.raises(ValueError, match="Commit SHA"):
        parse_snapshot(md)


def test_parse_snapshot_rejects_a_malformed_sha(tmp_path: Path) -> None:
    md = snapshot_md(tmp_path / "SNAPSHOT.md", "https://example.com/repo", BRANCH, "abc123")

    with pytest.raises(ValueError, match="40"):
        parse_snapshot(md)


def test_the_committed_snapshot_file_parses() -> None:
    snap = parse_snapshot(REAL_SNAPSHOT)

    assert snap.repo == "https://github.com/kubernetes/website"
    assert snap.branch.startswith("release-1.")
    assert len(snap.sha) == 40


# --- fetch_snapshot -------------------------------------------------------


def test_fetch_copies_only_english_docs_examples_and_includes(
    tmp_path: Path, remote: tuple[Path, str]
) -> None:
    repo, sha = remote
    md = snapshot_md(tmp_path / "SNAPSHOT.md", str(repo), BRANCH, sha)
    dest = tmp_path / "raw"

    fetch_snapshot(md, dest)

    assert (dest / "docs/concepts/a.md").read_text() == "old text\n"
    assert (dest / "examples/pod.yaml").read_text() == "kind: Pod\n"
    assert (dest / "includes/note.md").read_text() == "a shared note\n"
    assert sorted(p.name for p in dest.iterdir()) == ["docs", "examples", "includes"]


def test_fetch_returns_the_pinned_sha(tmp_path: Path, remote: tuple[Path, str]) -> None:
    repo, sha = remote
    md = snapshot_md(tmp_path / "SNAPSHOT.md", str(repo), BRANCH, sha)

    assert fetch_snapshot(md, tmp_path / "raw") == sha


def test_fetch_uses_the_pinned_sha_even_after_the_branch_moves_on(
    tmp_path: Path, remote: tuple[Path, str]
) -> None:
    repo, pinned_sha = remote
    write(repo, "content/en/docs/concepts/a.md", "NEW text\n")
    write(repo, "content/en/docs/concepts/new.md", "a page added later\n")
    commit_all(repo, "branch moves on")
    md = snapshot_md(tmp_path / "SNAPSHOT.md", str(repo), BRANCH, pinned_sha)
    dest = tmp_path / "raw"

    fetch_snapshot(md, dest)

    assert (dest / "docs/concepts/a.md").read_text() == "old text\n"
    assert not (dest / "docs/concepts/new.md").exists()


def test_fetch_refuses_to_overwrite_an_existing_snapshot(
    tmp_path: Path, remote: tuple[Path, str]
) -> None:
    repo, sha = remote
    md = snapshot_md(tmp_path / "SNAPSHOT.md", str(repo), BRANCH, sha)
    dest = tmp_path / "raw"
    (dest / "docs").mkdir(parents=True)
    (dest / "docs/mine.md").write_text("do not touch\n")

    with pytest.raises(SnapshotExistsError, match=sha):
        fetch_snapshot(md, dest)

    assert (dest / "docs/mine.md").read_text() == "do not touch\n"


def test_fetch_accepts_an_existing_but_empty_destination(
    tmp_path: Path, remote: tuple[Path, str]
) -> None:
    repo, sha = remote
    md = snapshot_md(tmp_path / "SNAPSHOT.md", str(repo), BRANCH, sha)
    dest = tmp_path / "raw"
    dest.mkdir()

    fetch_snapshot(md, dest)

    assert (dest / "docs/concepts/a.md").exists()


def test_fetch_failure_names_the_repo_and_branch(tmp_path: Path) -> None:
    missing_repo = tmp_path / "does-not-exist"
    sha = "d443828423edf828d2ce50f05c2d394357c99bf9"
    md = snapshot_md(tmp_path / "SNAPSHOT.md", str(missing_repo), BRANCH, sha)

    with pytest.raises(FetchError) as excinfo:
        fetch_snapshot(md, tmp_path / "raw")

    assert str(missing_repo) in str(excinfo.value)
    assert BRANCH in str(excinfo.value)

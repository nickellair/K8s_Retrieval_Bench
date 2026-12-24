"""Pin and fetch the Kubernetes docs snapshot.

``data/SNAPSHOT.md`` records the repository, branch and commit SHA. Fetching
always uses the recorded SHA, never the current head of the branch, so every
run of the project sees the same files.
"""

import os
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

# Folders copied out of the repo's ``content/en`` tree, and the names they get
# under the destination.
CONTENT_DIRS = ("docs", "examples", "includes")

_SHA_RE = re.compile(r"[0-9a-f]{40}")
_ROW_RE = re.compile(r"^\|\s*(?P<field>[^|]+?)\s*\|\s*(?P<value>[^|]+?)\s*\|\s*$")


class FetchError(RuntimeError):
    """The snapshot could not be fetched from the remote."""


class SnapshotExistsError(FileExistsError):
    """The destination already holds a snapshot and is not overwritten."""


@dataclass(frozen=True)
class Snapshot:
    repo: str
    branch: str
    sha: str


def parse_snapshot(path: Path) -> Snapshot:
    """Read the pin table in ``SNAPSHOT.md``."""
    values: dict[str, str] = {}
    for line in Path(path).read_text().splitlines():
        row = _ROW_RE.match(line)
        if row:
            values[row["field"]] = row["value"].strip("`")

    for field in ("Repository", "Branch", "Commit SHA"):
        if field not in values:
            raise ValueError(f"{path}: no '{field}' row in the pin table")

    sha = values["Commit SHA"]
    if not _SHA_RE.fullmatch(sha):
        raise ValueError(f"{path}: Commit SHA must be 40 lowercase hex characters, got {sha!r}")

    return Snapshot(repo=values["Repository"], branch=values["Branch"], sha=sha)


def _git(cwd: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=cwd,
        check=True,
        capture_output=True,
        text=True,
        env={**os.environ, "GIT_TERMINAL_PROMPT": "0"},
    )
    return result.stdout.strip()


def fetch_snapshot(snapshot_path: Path, dest: Path) -> str:
    """Copy the pinned English docs into ``dest`` and return the pinned SHA.

    Refuses to write into a destination that already has files.
    """
    snap = parse_snapshot(snapshot_path)
    dest = Path(dest)

    if dest.exists() and any(dest.iterdir()):
        raise SnapshotExistsError(
            f"{dest} already holds a snapshot; not overwriting. Pinned SHA: {snap.sha}"
        )

    paths = [f"content/en/{name}" for name in CONTENT_DIRS]
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        try:
            _git(work, "init", "--quiet")
            _git(work, "fetch", "--quiet", "--depth", "1", snap.repo, snap.sha)
            fetched = _git(work, "rev-parse", "FETCH_HEAD")
            if fetched != snap.sha:
                raise FetchError(
                    f"{snap.repo} ({snap.branch}) returned {fetched}, expected {snap.sha}"
                )
            _git(work, "checkout", "--quiet", "FETCH_HEAD", "--", *paths)
        except subprocess.CalledProcessError as err:
            raise FetchError(
                f"could not fetch {snap.sha} from {snap.repo} (branch {snap.branch}): "
                f"{err.stderr.strip()}"
            ) from err

        dest.mkdir(parents=True, exist_ok=True)
        for name in CONTENT_DIRS:
            shutil.copytree(work / "content" / "en" / name, dest / name)

    return snap.sha

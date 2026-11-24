"""Fetch pinned public archives without importing or executing their contents."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
from pathlib import Path, PurePosixPath
import re
from urllib.request import Request, urlopen
from zipfile import ZipFile

from ..repair_check_pilot.intake import read, save, sha
from .frame import PROJECTS, WORK


def checkout(task):
    return WORK / "sources" / task["base"]


def archive(task, revision):
    return WORK / "archives" / f"{task[revision]}.zip"


def pinned(task, rev):
    dest = archive(task, rev)
    dest.parent.mkdir(exist_ok=True, parents=True)
    oid = task[rev]
    if task["repo"] not in PROJECTS or not re.fullmatch("[a-f0-9]{40}", oid):
        raise ValueError("Unexpected upstream or pin")
    if not dest.exists():
        req = Request(f"https://codeload.github.com/{task['repo']}/zip/{oid}",
                      headers={"User-Agent": "ContextResearch-trace-study"})
        partial = dest.with_suffix(".part")
        with urlopen(req, timeout=90) as reply, partial.open("wb") as out:
            size = 0
            while block := reply.read(1024 * 1024):
                size += len(block)
                if size > 80_000_000:
                    raise ValueError("Archive exceeds bound")
                out.write(block)
        partial.replace(dest)
    return dest


def members(z):
    entries = {}
    for item in z.infolist():
        parts = PurePosixPath(item.filename).parts[1:]
        if not parts or item.is_dir():
            continue
        if any(p in (".", "..") or ":" in p or "\\" in p for p in parts):
            raise ValueError("Unsafe upstream archive name")
        if (item.external_attr >> 16) & 0o170000 == 0o120000:
            continue
        entries["/".join(parts)] = item
    return entries


def get(task):
    root = checkout(task)
    meta = WORK / "provenance" / (task["id"] + ".json")
    if meta.is_file():
        return
    records = {}
    for rev in ("base", "head"):
        path = pinned(task, rev)
        with ZipFile(path) as z:
            entries = members(z)
            if sum(m.file_size for m in entries.values()) > 500_000_000:
                raise ValueError("Expanded archive exceeds bound")
            if rev == "base":
                for rel, item in entries.items():
                    # Windows rejects archive paths used as POSIX-only test fixtures.
                    # Keep their names for the qualification record and omit only
                    # paths which cannot be represented by this platform.
                    if any(re.search(r'[<>:"|?*]', part) or part.endswith((".", " "))
                           for part in PurePosixPath(rel).parts):
                        continue
                    target = root / rel
                    if not target.resolve().is_relative_to(root.resolve()):
                        raise ValueError("Archive outside target")
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(z.read(item))
            with path.open("rb") as stream:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
            records[rev] = {"commit": task[rev], "archive_sha256": digest, "bytes": path.stat().st_size,
                            "source_sha256": sha(z.read(entries[task["file"]]))}
    save(meta, records)
    print("fetched", task["id"], flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("batch", type=Path)
    args = p.parse_args()
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(get, read(args.batch)))

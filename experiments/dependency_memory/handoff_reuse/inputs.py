"""Acquire public sdists and materialize verified pure-Python sources offline."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import tarfile
import time
from urllib.parse import urlsplit
from urllib.request import urlopen
import zipfile

PACKAGE = Path(__file__).resolve().parent
ROOT = PACKAGE.parents[2]
RESULT = PACKAGE.parent / "results" / "handoff_reuse_2026-11-18"
BUILD = ROOT / "build" / "handoff-reuse-20261118"
RELEASES = {
    "more-itertools": ("more_itertools", "10.5.0", "10.6.0"),
    "toolz": ("toolz", "0.12.1", "1.0.0"),
    "sortedcontainers": ("sortedcontainers", "2.3.0", "2.4.0"),
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")


def fetch():
    manifest = RESULT / "sources.json"
    if manifest.exists():
        raise FileExistsError(manifest)
    records = []
    for name, (_, *versions) in RELEASES.items():
        for version in versions:
            start = time.perf_counter()
            url = f"https://pypi.org/pypi/{name}/{version}/json"
            with urlopen(url, timeout=40) as response:
                meta = json.load(response)
            (item,) = [v for v in meta["urls"] if v["packagetype"] == "sdist"]
            remote = urlsplit(item["url"])
            if (remote.scheme, remote.hostname) != ("https", "files.pythonhosted.org"):
                raise ValueError("Unexpected source distribution host")
            filename = item["filename"]
            if not re.fullmatch(r"[\w.-]+", filename):
                raise ValueError("Unexpected source archive name")
            target = RESULT / "source_archives" / filename
            if target.exists():
                payload = target.read_bytes()
            else:
                with urlopen(item["url"], timeout=40) as response:
                    payload = response.read(16_000_001)
            if len(payload) != item["size"] or digest(payload) != item["digests"]["sha256"]:
                raise ValueError(f"Release bytes differ for {name} {version}")
            target.parent.mkdir(parents=True, exist_ok=True)
            if not target.exists():
                target.write_bytes(payload)
            records.append(dict(project=name, version=version, filename=filename, sha256=digest(payload),
                                bytes=len(payload), metadata_url=url, archive_url=item["url"],
                                uploaded=item["upload_time_iso_8601"], seconds=time.perf_counter()-start))
    write_json(manifest, dict(acquired_utc=datetime.now(timezone.utc).isoformat(), releases=records))


def materialize():
    releases = json.loads((RESULT / "sources.json").read_bytes())["releases"]
    inventory = []
    for row in releases:
        source = RESULT / "source_archives" / row["filename"]
        if digest(source.read_bytes()) != row["sha256"]:
            raise ValueError(f"Source binding changed: {source}")
        module = RELEASES[row["project"]][0]
        target = BUILD / "sources" / row["project"] / row["version"]
        start = time.perf_counter()
        if zipfile.is_zipfile(source):
            with zipfile.ZipFile(source) as archive:
                members = {p: archive.read(p) for p in archive.namelist() if p.endswith(".py")}
        else:
            with tarfile.open(source) as archive:
                members = {m.name: archive.extractfile(m).read() for m in archive
                           if m.isfile() and m.name.endswith(".py")}
        paths = set()
        for name, data in members.items():
            parts = PurePosixPath(name).parts[1:]
            if parts[:1] == ("src",):
                parts = parts[1:]
            if not parts or parts[0] != module or any(not re.fullmatch(r"[\w.-]+", x) or x in (".", "..") for x in parts):
                continue
            dest = target.joinpath(*parts)
            dest.parent.mkdir(parents=True, exist_ok=True)
            if dest.is_file() and dest.read_bytes() != data:
                raise ValueError(f"Unexpected preexisting materialization: {dest}")
            if not dest.exists():
                dest.write_bytes(data)
            paths.add(dest)
        if target / module / "__init__.py" not in paths or set(target.rglob("*.py")) != paths:
            raise ValueError(f"Incomplete or mixed source tree for {module}")
        inventory.append(dict(project=row["project"], version=row["version"], files=len(paths),
                              bytes=sum(p.stat().st_size for p in paths), seconds=time.perf_counter()-start))
    return inventory


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("acquire", "materialize"))
    args = parser.parse_args()
    if args.action == "acquire":
        fetch()
    else:
        print(json.dumps(materialize(), indent=2))

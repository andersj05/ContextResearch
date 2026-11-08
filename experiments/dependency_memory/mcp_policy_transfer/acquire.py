"""Bounded public source downloads for the frozen intake; never model traffic."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import urllib.request
from datetime import datetime, timezone
from ..native_tool_transfer.source import extract_source

ROOT = Path(__file__).resolve().parents[3]
RUN = ROOT / 'experiments/dependency_memory/results/mcp_policy_transfer_2026-11-08'
WORK = ROOT / 'build/mcp-policy-transfer/20261108'


def acquire(repo, commit, identity, attempt=1):
    if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+', repo):
        raise ValueError('Invalid public repository')
    if not re.fullmatch(r'[a-f0-9]{40}', commit):
        raise ValueError('Full immutable commit required')
    if not re.fullmatch(r'[a-z0-9-]+', identity):
        raise ValueError('Invalid identity')
    url = f'https://codeload.github.com/{repo}/tar.gz/{commit}'
    path = RUN / 'source_archives' / (identity + '.tar.gz')
    if attempt < 1:
        raise ValueError('Attempt must be positive')
    suffix = '' if attempt == 1 else f'-attempt{attempt:02d}'
    record_path = RUN / 'intake' / (identity + '-archive' + suffix + '.json')
    if record_path.exists() or path.exists():
        raise FileExistsError('Never overwrite a saved intake asset')
    path.parent.mkdir(parents=True, exist_ok=True)
    record = {'repo': repo, 'commit': commit, 'url': url,
              'started_utc': datetime.now(timezone.utc).isoformat(),
              'attempt': attempt, 'driver_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'limit_bytes': 25_000_000, 'destination': path.relative_to(RUN).as_posix()}
    try:
        request = urllib.request.Request(url, headers={'User-Agent': 'ContextResearch-public-task-intake'})
        with urllib.request.urlopen(request, timeout=60) as response:
            if response.url != url:
                raise ValueError('Unexpected archive redirect: ' + response.url)
            data = response.read(record['limit_bytes'] + 1)
        if len(data) > record['limit_bytes']:
            raise ValueError('Compressed archive exceeds intake bound')
        with path.open('xb') as output:
            output.write(data)
        record.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
        destination = WORK / 'sources' / identity
        extract_source(path, destination)
        record.update(success=True, extracted_to=destination.relative_to(ROOT).as_posix())
    except Exception as error:
        record.update(success=False, error_type=type(error).__name__, error=str(error))
        raise
    finally:
        record['finished_utc'] = datetime.now(timezone.utc).isoformat()
        with record_path.open('x', encoding='utf-8', newline='\n') as output:
            json.dump(record, output, indent=2)
            output.write('\n')
    print(json.dumps(record), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repo')
    parser.add_argument('commit')
    parser.add_argument('identity')
    parser.add_argument('--attempt', type=int, default=1)
    args = parser.parse_args()
    acquire(args.repo, args.commit, args.identity, args.attempt)

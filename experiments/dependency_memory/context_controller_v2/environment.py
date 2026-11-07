"""Acquire a pinned legacy timezone data asset; never install its Python code."""
import hashlib
import io
import json
import urllib.request
import zipfile
from datetime import datetime, timezone
from .config import RUN


def acquire_zoneinfo():
    destination = RUN / 'runtime_assets'
    destination.mkdir(parents=True, exist_ok=True)
    metadata_url = 'https://pypi.org/pypi/python-dateutil/2.9.0.post0/json'
    with urllib.request.urlopen(metadata_url, timeout=60) as response:
        metadata = json.load(response)
    wheel = next(item for item in metadata['urls'] if item['filename'].endswith('.whl'))
    with urllib.request.urlopen(wheel['url'], timeout=60) as response:
        data = response.read()
    digest = hashlib.sha256(data).hexdigest()
    if digest != wheel['digests']['sha256']:
        raise ValueError('Upstream wheel digest mismatch')
    member = 'dateutil/zoneinfo/dateutil-zoneinfo.tar.gz'
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        asset = archive.read(member)
    path = destination / 'dateutil-zoneinfo.tar.gz'
    with path.open('xb') as output:
        output.write(asset)
    record = dict(acquired_utc=datetime.now(timezone.utc).isoformat(),
                  metadata_url=metadata_url, source_url=wheel['url'],
                  wheel_sha256=digest, member=member,
                  asset_sha256=hashlib.sha256(asset).hexdigest(),
                  purpose='Legacy dateutil base archive omits its packaged timezone database; data only, no Python code copied.')
    (destination / 'provenance.json').write_text(json.dumps(record, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(record))


if __name__ == '__main__':
    acquire_zoneinfo()

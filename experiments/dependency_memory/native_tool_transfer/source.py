"""Materialize exact archive files plus explicitly declared directory aliases."""
from pathlib import Path
import shutil
import tarfile


def extract_source(archive, destination, aliases=()):
    destination = Path(destination).resolve()
    expected = {row['path']: row['target'] for row in aliases}
    if len(expected) != len(aliases):
        raise ValueError('Duplicate directory alias')
    entries, links = [], {}
    with tarfile.open(archive, 'r:gz') as stream:
        members = stream.getmembers()
        if len(members) > 25000 or sum(m.size for m in members) > 128 * 1024 * 1024:
            raise ValueError('Expanded source exceeds bounds')
        for member in members:
            parts = Path(member.name).parts[1:]
            if not parts:
                continue
            relative = Path(*parts).as_posix()
            target = destination.joinpath(*parts).resolve()
            if '..' in parts or not target.is_relative_to(destination):
                raise ValueError('Archive path escapes source')
            if member.issym() and expected.get(relative) == member.linkname:
                links[relative] = member.linkname
            elif member.isdir() or member.isfile():
                entries.append((member, target))
            else:
                raise ValueError('Undeclared archive link or special entry: ' + relative)
        if links != expected:
            raise ValueError('Declared directory aliases differ from archive')
        for alias in links:
            referent = (destination / alias).parent.joinpath(links[alias]).resolve()
            if not referent.is_relative_to(destination) or referent == destination / alias:
                raise ValueError('Directory alias escapes source or refers to itself')
            if any(target.is_relative_to(destination / alias) for _, target in entries):
                raise ValueError('Archive contains entries under its alias')
        # Validate every entry before creating any destination.
        destination.mkdir(parents=True, exist_ok=False)
        for member, target in entries:
            if member.isdir():
                target.mkdir(parents=True, exist_ok=True)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(stream.extractfile(member).read())
    for relative, link in links.items():
        target = destination / relative
        referent = (target.parent / link).resolve()
        if not referent.is_relative_to(destination) or not referent.is_dir() or target.exists():
            raise ValueError('Invalid internal directory alias')
        shutil.copytree(referent, target)
    return destination

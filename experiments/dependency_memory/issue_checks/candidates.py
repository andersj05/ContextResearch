"""Reconstruct historical module bytes and enumerate the frozen partial-fix controls."""
from difflib import SequenceMatcher

from ..repair_check_pilot.intake import sha


def edits(base, head):
    old = base.splitlines(keepends=True)
    new = head.splitlines(keepends=True)
    matcher = SequenceMatcher(None, old, new, autojunk=False)
    return [
        (start, stop, b"".join(new[left:right]).decode("utf8"))
        for kind, start, stop, left, right in matcher.get_opcodes()
        if kind != "equal"
    ]


def apply_edits(base, selected):
    lines = base.splitlines(keepends=True)
    output = []
    at = 0
    for start, stop, replacement in selected:
        if not at <= start <= stop <= len(lines):
            raise ValueError("Unordered or out-of-range edit")
        output.extend(lines[at:start])
        output.append(replacement.encode("utf8"))
        at = stop
    return b"".join([*output, *lines[at:]])


def historical_modules(base, history):
    versions = {}
    for entry in history["versions"]:
        if entry.get("disposition") == "admitted":
            data = apply_edits(base, entry["edits"])
            if sha(data) != entry["sha256"]:
                raise ValueError("Intermediate module mismatch: " + entry["commit"])
            versions[entry["commit"]] = data
    return versions


def partials(base, head, cap=12):
    changes = edits(base, head)
    if apply_edits(base, changes) != head:
        raise ValueError("The complete edit list does not reproduce the accepted source")
    seen = {sha(base): "base", sha(head): "accepted"}
    rows = []
    admitted = {}
    for i, edit in enumerate(changes):
        for name, selected in (("omit", changes[:i] + changes[i+1:]), ("only", [edit])):
            label = f"{name}-{i+1}"
            content = apply_edits(base, selected)
            digest = sha(content)
            row = {"label": label, "sha256": digest}
            rows.append(row)
            if digest in seen:
                row["disposition"] = "same as " + seen[digest]
                continue
            seen[digest] = label
            try:
                compile(content, "<candidate>", "exec", dont_inherit=True)
            except (SyntaxError, ValueError) as exc:
                row["disposition"] = "syntax failure"
                row["line"] = getattr(exc, "lineno", None)
                continue
            if len(admitted) == cap:
                row["disposition"] = "over cap"
                continue
            row["disposition"] = "admitted"
            admitted[label] = content
    return rows, admitted

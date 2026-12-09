"""Package the harness design article, offline analyses and source data for Overleaf."""

import argparse
import json
from pathlib import Path
import re
import tempfile
import zipfile


ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "paper/harness-design"
STUDIES = ROOT / "experiments/dependency_memory"
RESULTS = STUDIES / "results"


def source_files():
    tex_sources = set()
    pending = ["main.tex", "technical-supplement.tex", "routing-supplement.tex"]
    while pending:
        name = pending.pop()
        if name in tex_sources:
            continue
        tex_sources.add(name)
        body = (PAPER / name).read_text(encoding="utf-8")
        for section in re.findall(r"^[ \t]*\\input\{([^}]+)\}", body, re.MULTILINE):
            pending.append(f"{section}.tex")
    for name in sorted(tex_sources):
        yield name, PAPER / name
    for name in ("design_checks.py", "check_certificates.py", "check_workload.py", "measurement_checks.py",
                 "handoff_analysis.py", "repair_audit.py", "design-frontier.py", "design-frontier.pdf",
                 "menu-geometry.py", "menu-geometry.pdf", "routing-figure.py", "routing-thresholds.pdf",
                 "retirement-bounds.py", "retirement-bounds.pdf",
                 "retry-outcomes.py", "retry-outcomes.pdf",
                 "neurips_2026.sty", "REPRODUCTION.md"):
        yield name, PAPER / name

    lean = PAPER / "lean"
    for name in (".gitignore", "Audit.lean", "Harness.lean", "check.py", "lake-manifest.json",
                 "lakefile.toml", "lean-toolchain", "README.md"):
        yield f"lean/{name}", lean / name
    for path in sorted((lean / "Harness").glob("*.lean")):
        yield f"lean/Harness/{path.name}", path

    for name in ("compatibility.py", "exact_chain.py", "test_exact_chain.py"):
        yield f"memory/{name}", STUDIES / name
    for name in ("compatibility_certificate.json", "exact_chain_certificate.json"):
        yield f"replication-results/{name}", RESULTS / name
    for name in ("LIVE_DEPENDENCY_RESEARCH_PROPOSAL_2026-09-16.md", "EXACT_CHAIN_OPTIMUM_2026-09-19.md"):
        yield f"research/{name}", ROOT / "research" / name

    timing = RESULTS / "handoff_reuse_2026-11-18"
    for name in ("freeze.json", "sources.json", "REPORT.md"):
        yield f"replication-data/{name}", timing / name
    yield "replication-data/PROTOCOL.md", STUDIES / "handoff_reuse/PROTOCOL.md"
    schedule = json.loads((timing / "freeze.json").read_bytes())["schedule"]
    for block in schedule:
        for suffix in (".jsonl", ".done.json"):
            name = block["block"] + suffix
            yield f"replication-data/sessions/{name}", timing / "sessions" / name

    for name in ("design-optimum.json", "exact-certificates.json", "handoff-evaluation.json"):
        yield f"replication-results/{name}", RESULTS / "harness_decisions_2026-12-06" / name

    repair = RESULTS / "harness_decisions_2026-12-07"
    yield "replication-data/repair-routing-input.json", repair / "repair-routing-input.json"
    yield "replication-results/measurement-bounds.json", repair / "measurement-bounds.json"
    guard = RESULTS / "guard_feedback_2026-11-26"
    yield "replication-data/import-check.json.gz", guard / "import-check.json.gz"
    for name in ("final-grades.json.gz", "replication-results.json", "check-timing.json", "METHOD.md"):
        yield f"replication-data/guard-feedback/{name}", guard / name
    for name in ("PROTOCOL.md", "REPLICATION.md"):
        yield f"replication-data/guard-feedback/{name}", STUDIES / "guard_feedback" / name
    revised = RESULTS / "harness_decisions_2026-12-08"
    for name in ("repair-routing-audit.json", "workload-checks.json"):
        yield f"replication-results/{name}", revised / name
    yield "study-design.md", STUDIES / "repair_check_evaluation/DESIGN.md"


def package(destination):
    # Write beside the target so publication is atomic and an interrupted run keeps the previous ZIP.
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as temp:
        pending = Path(temp.name)
    try:
        with zipfile.ZipFile(pending, "w") as archive:
            for name, path in sorted(source_files()):
                member = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                member.create_system = 3
                member.external_attr = 0o100644 << 16
                archive.writestr(member, path.read_bytes(), zipfile.ZIP_DEFLATED, compresslevel=9)
        pending.replace(destination)
    finally:
        pending.unlink(missing_ok=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "output/overleaf/harness-design.zip")
    args = parser.parse_args()
    package(args.output)

#!/usr/bin/env python3
"""Build the dated coding-tools report from saved evidence, without running studies."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "experiments/dependency_memory/results"
TEMPLATE = ROOT / "scripts/templates/coding_tools_findings.html"
OUTPUT = ROOT / "docs/coding-tools-findings-2026-11-08.html"
SOURCES = {
    "v1": "context_controller_2026-11-06/report.json",
    "v2": "context_controller_v2_2026-11-06/report.json",
    "fresh": "decision_tools_fresh_2026-11-06/final_summary.json",
    "gate": "decision_tools_fresh_2026-11-06/final_gate.json",
    "mechanism": "decision_tools_fresh_2026-11-06/mechanism/final.json",
    "native": "native_tool_transfer_2026-11-08/closure.json",
    "ablation": "quality_objective_diagnostic_2026-11-08/audit.json",
    "representation": "quality_objective_diagnostic_2026-11-08/representation_summary.json",
    "cohort": "mcp_policy_transfer_2026-11-08/intake/cohort-selection.json",
}
TASK_NAMES = {
    "b1": "Async overlay default", "b2": "Missing singleton: copy & pickle",
    "b3": "ClassVar forward references", "b4": "Nested validator state",
    "b5": "Empty Pluck key", "b6": "Nested partial alias",
    "b7": "Out-of-order table rendering", "b8": "Sibling data preservation",
}
REPO_NAMES = {"pallets/jinja": "Jinja", "python-attrs/attrs": "attrs",
              "marshmallow-code/marshmallow": "Marshmallow", "python-poetry/tomlkit": "TOMLKit"}


def pct(ratio: float) -> str:
    return f"{100 * (ratio - 1):+.2f}%".replace("-", "−")


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


class LinkAudit(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.ids: set[str] = set()
        self.links: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if values.get("id"):
            require(values["id"] not in self.ids, f"Duplicate ID: {values['id']}")
            self.ids.add(values["id"])
        for attr in ("href", "src"):
            if values.get(attr):
                self.links.append(values[attr])

    def verify(self) -> None:
        for link in self.links:
            parsed = urlsplit(link)
            require(not parsed.scheme and not parsed.netloc, f"Report must stay offline: {link}")
            if not parsed.path:
                require(parsed.fragment in self.ids, f"Missing anchor: {link}")
            else:
                target = (OUTPUT.parent / unquote(parsed.path)).resolve()
                require(target.is_relative_to(ROOT) and target.is_file(), f"Invalid source link: {link}")


def build() -> str:
    data = {key: json.loads((RESULTS / path).read_text(encoding="utf-8")) for key, path in SOURCES.items()}
    fresh, gate, native = data["fresh"], data["gate"], data["native"]
    reader, bundle = fresh["arms"]["reader"], fresh["arms"]["bundle"]
    require(fresh["complete_accounting"], "The main comparison requires complete accounting")
    require(gate["all_source_reads_exact_and_captured"], "Source audit must pass")
    require(gate["all_saved_patches_replayed"] == gate["all_native_identities_completed"] == 32, "Replay coverage changed")
    require(gate["quality_path"] and not gate["efficiency_path"], "Review the dated gate interpretation")
    for path, expected in gate["bindings"].items():
        require(hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == expected, f"Gate binding changed: {path}")
    for arm_name, arm in (("reader", reader), ("bundle", bundle)):
        require(sum(row[f"{arm_name}_success"] for row in fresh["tasks"]) == arm["saved_patch_passes"], "Task pass totals disagree")
        require(sum(row[f"{arm_name}_tokens"] for row in fresh["tasks"]) == arm["reported_input_plus_output"], "Token totals disagree")
        require(math.isclose(sum(row[f"{arm_name}_seconds"] for row in fresh["tasks"]), arm["observed_wall_seconds"]), "Time totals disagree")
    require((reader["saved_patch_passes"], bundle["saved_patch_passes"]) == (13, 15), "Review the dated narrative")
    require(native["recorded_helper_calls"] == 0 and data["cohort"]["model_calls"] == 0, "Review adoption/unperformed claims")
    gain = bundle["saved_patch_passes"] - reader["saved_patch_passes"]
    extra_tokens = bundle["reported_input_plus_output"] - reader["reported_input_plus_output"]
    threshold = extra_tokens / gain
    values = {
        "READER_PASSES": reader["saved_patch_passes"], "BUNDLE_PASSES": bundle["saved_patch_passes"],
        "TOKEN_DELTA": pct(fresh["pooled_token_ratio"]), "TIME_DELTA": pct(fresh["pooled_time_ratio"]),
        "UNCACHED_DELTA": pct(bundle["uncached_input_plus_output"] / reader["uncached_input_plus_output"]),
        "PACKET_DELTA": pct(bundle["response_bytes"] / reader["response_bytes"]),
        "READER_TOKENS": f'{reader["reported_input_plus_output"]:,}',
        "BUNDLE_TOKENS": f'{bundle["reported_input_plus_output"]:,}',
        "READER_UNCACHED": f'{reader["uncached_input_plus_output"]:,}',
        "BUNDLE_UNCACHED": f'{bundle["uncached_input_plus_output"]:,}',
        "READER_SECONDS": f'{reader["observed_wall_seconds"]:,.2f}',
        "BUNDLE_SECONDS": f'{bundle["observed_wall_seconds"]:,.2f}',
        "READER_BYTES": f'{reader["response_bytes"]:,}', "BUNDLE_BYTES": f'{bundle["response_bytes"]:,}',
        "HELPER_ADMISSIONS": native["helper_enabled_admissions"], "NATIVE_ADMITTED": native["admitted"],
        "NATIVE_COMPLETED": native["counts"]["known_completion"],
        "NATIVE_UNRUN": native["counts"]["not_admitted_after_stop"],
        "REPLAY_CASES": f'{gate["reproduced_case_outcomes"]:,}',
        "THRESHOLD": f"{threshold:,.1f}", "EXTRA_TOKENS": f"{extra_tokens:,}",
        "V1_TOKEN_DELTA": pct(data["v1"]["arms"]["adaptive"]["total_tokens"] / data["v1"]["arms"]["reader"]["total_tokens"]),
        "V1_TIME_DELTA": pct(data["v1"]["arms"]["adaptive"]["observed_wall_seconds"] / data["v1"]["arms"]["reader"]["observed_wall_seconds"]),
        "ABLATION_CHANGED": data["ablation"]["source_differences"],
        "ABLATION_COST_BYTES": f'{data["ablation"]["totals"]["cost"]["packet_bytes"]:,}',
        "ABLATION_BUNDLE_BYTES": f'{data["ablation"]["totals"]["bundle"]["packet_bytes"]:,}',
        "ABLATION_DELTA": pct(data["ablation"]["totals"]["bundle"]["packet_bytes"] / data["ablation"]["totals"]["cost"]["packet_bytes"]),
        "FRESH_TASKS": len(data["cohort"]["selected"]),
    }
    for key in ("reader", "bundle"):
        passes = fresh["arms"][key]["saved_patch_passes"]
        values[f"{key.upper()}_DOTS"] = "".join(
            f'<span class="dot {"pass" if i < passes else "fail"}" aria-hidden="true">{"✓" if i < passes else "×"}</span>'
            for i in range(fresh["arms"][key]["scheduled"]))
    rows = []
    for row in fresh["tasks"]:
        improved = row["bundle_success"] > row["reader_success"]
        rows.append(f'''<tr class="{'improved' if improved else 'unchanged'}">
          <th scope="row"><span class="repo">{REPO_NAMES[row['repo']]}</span>{escape(TASK_NAMES[row['task_id']])}</th>
          <td>{row['reader_success']}/2</td><td>{row['bundle_success']}/2{' <span class="extra">+1</span>' if improved else ''}</td>
          <td>{pct(row['token_ratio'])}</td><td>{pct(row['time_ratio'])}</td></tr>''')
    values["TASK_ROWS"] = "\n".join(rows)
    manifest = {str((RESULTS / path).relative_to(ROOT)).replace("\\", "/"): hashlib.sha256((RESULTS / path).read_bytes()).hexdigest() for path in SOURCES.values()}
    values["SOURCE_ROWS"] = "\n".join(f'<li><a href="../{escape(path)}">{escape(path.split("results/")[1])}</a><code>{digest}</code></li>' for path, digest in manifest.items())
    values["REPORT_DATA"] = json.dumps({
        "as_of": "2026-11-08", "readerTokens": reader["reported_input_plus_output"],
        "bundleTokens": bundle["reported_input_plus_output"],
        "readerFailures": reader["scheduled"] - reader["saved_patch_passes"],
        "bundleFailures": bundle["scheduled"] - bundle["saved_patch_passes"],
        "breakEven": threshold, "sources_sha256": manifest,
    }, ensure_ascii=True).replace("<", "\\u003c")
    template = TEMPLATE.read_text(encoding="utf-8")
    require(set(re.findall(r"@@([A-Z0-9_]+)@@", template)) <= values.keys(), "Unknown template substitution")
    rendered = re.sub(r"@@([A-Z0-9_]+)@@", lambda match: str(values[match[1]]), template)
    audit = LinkAudit()
    audit.feed(rendered)
    audit.verify()
    return rendered


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check saved report freshness and evidence links without writing")
    args = parser.parse_args()
    rendered = build()
    if args.check:
        require(OUTPUT.is_file() and OUTPUT.read_text(encoding="utf-8") == rendered, "Report is stale; run this builder")
        print("Report is current; saved evidence arithmetic, gate bindings and local links verified.")
    else:
        OUTPUT.write_text(rendered, encoding="utf-8", newline="\n")
        print(f"Wrote {OUTPUT.relative_to(ROOT)} ({len(rendered.encode('utf-8')):,} bytes); no experiments run.")


if __name__ == "__main__":
    main()

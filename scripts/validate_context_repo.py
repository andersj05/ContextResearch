#!/usr/bin/env python3
"""Read-only, offline checks for the research workspace and committed evidence."""
from __future__ import annotations

import argparse
import csv
from decimal import Decimal, InvalidOperation
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote

# Validation must not write bytecode into the repository.
sys.dont_write_bytecode = True
from build_paper import citation_keys, read_bibliography
from build_experiment_index import read_catalog, validate as validate_experiment_catalog

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def rows(path: str) -> list[dict[str, str]]:
    with (ROOT / path).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def inside(path: Path) -> bool:
    return path.resolve().is_relative_to(ROOT)


def _canonical_hash(value) -> str:
    data = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def _strict_json(text):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate JSON key")
            result[key] = value
        return result
    def invalid_constant(_):
        raise ValueError("nonfinite JSON constant")
    return json.loads(text, object_pairs_hook=unique, parse_constant=invalid_constant)


def validate_luna_runs(results: Path) -> tuple[dict, list[str]]:
    """Check saved live evidence internally, without rerunning any model.

    Historical source hashes identify the code used then. They are deliberately
    not compared with today's files. Request and summary content, accounting,
    and the combined first-tranche ceilings remain independently checkable.
    """
    errors = []
    counts = {"luna_development_runs": 0, "luna_development_request_rows": 0,
              "completed_pilot_model_requests": 0, "completed_pilot_model_responses": 0}
    total_committed = Decimal(0)
    statuses = ("completed", "policy_failure", "transport_failure", "reserved")

    for directory in sorted(results.glob("luna_development_*")):
        if not directory.is_dir():
            continue
        files = [directory / name for name in ("manifest.json", "requests.jsonl", "summary.json")]
        # A live run writes its manifest and reservation ledger incrementally.
        # Only a saved summary marks evidence ready for finished-run checks.
        if not files[2].is_file():
            continue
        counts["luna_development_runs"] += 1
        prefix = directory.name
        def require(condition, message):
            if not condition:
                raise ValueError(message)
        try:
            require(all(path.is_file() for path in files), "missing manifest, request ledger, or summary")
            manifest = _strict_json(files[0].read_text(encoding="utf-8"))
            ledger = [_strict_json(line) for line in files[1].read_text(encoding="utf-8").splitlines() if line.strip()]
            summary = _strict_json(files[2].read_text(encoding="utf-8"))
            counts["luna_development_request_rows"] += len(ledger)
            require(type(manifest) is dict and type(summary) is dict, "manifest and summary must be objects")
            require(summary.get("fake") is False, "Luna evidence must be explicitly live")
            require(summary.get("manifest_sha256") == _canonical_hash(manifest), "manifest hash mismatch")
            require(summary.get("request_audit_sha256") == _canonical_hash(ledger), "request-ledger hash mismatch")
            cap = manifest.get("request_cap")
            require(type(cap) is int and 0 <= cap <= 96, "invalid declared request cap")
            require(summary.get("request_cap") == cap and len(ledger) <= cap, "request cap mismatch or exceeded")
            require(summary.get("request_attempts") == len(ledger), "summary request count mismatch")
            require(manifest.get("split") == "development" and manifest.get("heldout_requests") == 0
                    and summary.get("heldout_requests") == 0, "held-out calls are outside this tranche")
            for episode in manifest.get("stage_b", []) + summary.get("stage_b", []):
                require(episode.get("split") == "development", "non-development episode in live evidence")
            expected_counts = {status: sum(row.get("status") == status for row in ledger) for status in statuses}
            require(sum(expected_counts.values()) == len(ledger), "unknown request status")
            require(summary.get("attempt_status_counts") == expected_counts, "summary status counts mismatch")
            transport = manifest.get("transport")
            require(type(transport) is dict, "missing frozen transport contract")
            require(summary.get("transport_manifest") == transport, "summary transport differs from frozen manifest")
            require(transport.get("model") == "gpt-5.6-luna", "unexpected model")
            # Validate hash format only: later implementation edits do not make
            # a frozen historical run stale.
            for name, value in transport.get("source_sha256", {}).items():
                require(isinstance(name, str) and isinstance(value, str)
                        and re.fullmatch(r"[0-9a-f]{64}", value) is not None, "invalid historical source hash")
            final_budget = summary.get("cost_accounting", {}).get("credit_budget")
            require(type(final_budget) is dict, "missing final credit-equivalent budget")
            require(summary.get("cost_accounting", {}).get("api_dollars") == 0, "unexpected API billing")
            latest_budget = transport.get("budget")
            require(type(latest_budget) is dict, "missing initial credit-equivalent budget")
            dispatches = settled = failed = 0
            settled_credits = uncertain_credits = Decimal(0)
            for number, row in enumerate(ledger, 1):
                require(type(row.get("attempt")) is int and row["attempt"] == number, "nonsequential attempt numbers")
                request = row.get("request_utf8")
                require(isinstance(request, str), "missing exact request bytes")
                raw = request.encode("utf-8")
                require(type(row.get("request_bytes")) is int and row["request_bytes"] == len(raw), "request byte-length mismatch")
                require(row.get("request_sha256") == hashlib.sha256(raw).hexdigest(), "request hash mismatch")
                require(isinstance(row.get("evaluator_id"), str)
                        and row["evaluator_id"].startswith(("calibration/", "development/")), "unexpected evaluator split")
                metadata = row.get("provider_metadata")
                require(type(metadata) is dict and type(metadata.get("dispatched")) is bool, "missing dispatch classification")
                if not metadata["dispatched"]:
                    require(row["status"] == "transport_failure", "nondispatched request cannot be a model result")
                    continue
                dispatches += 1
                require(metadata.get("model") == "gpt-5.6-luna", "request model mismatch")
                accounting = metadata.get("credit_accounting")
                require(type(accounting) is dict, "dispatched request lacks reservation accounting")
                require(accounting.get("ticket") == dispatches, "nonsequential generation tickets")
                latest_budget = accounting.get("budget")
                require(type(latest_budget) is dict, "missing per-attempt budget snapshot")
                if accounting.get("status") == "settled":
                    settled += 1
                    usage = accounting.get("usage")
                    require(type(usage) is dict, "settled request lacks token accounting")
                    fields = ("inputTokens", "cachedInputTokens", "cacheWriteInputTokens",
                              "outputTokens", "reasoningOutputTokens", "totalTokens")
                    require(all(type(usage.get(key)) is int and usage[key] >= 0 for key in fields),
                            "invalid settled token counts")
                    require(0 < usage["inputTokens"] < 272_000 and usage["outputTokens"] <= 128_000,
                            "settled tokens exceed the reviewed envelope")
                    require(usage["cachedInputTokens"] + usage["cacheWriteInputTokens"] <= usage["inputTokens"]
                            and usage["reasoningOutputTokens"] <= usage["outputTokens"]
                            and usage["totalTokens"] == usage["inputTokens"] + usage["outputTokens"],
                            "inconsistent settled token buckets")
                    expected_credit = (Decimal(usage["inputTokens"]) * Decimal("6.25")
                                       + Decimal(usage["outputTokens"]) * 30) / 1_000_000
                    require(Decimal(accounting["conservative_credit_equivalent_exact"]) == expected_credit,
                            "settled credit equivalent disagrees with token accounting")
                    require(Decimal(str(accounting["conservative_credit_equivalent"])) == expected_credit,
                            "numeric settled credit equivalent disagrees with exact value")
                    settled_credits += expected_credit
                    require(metadata.get("harness_termination") == "session_budget_exceeded", "missing controlled generation guard")
                elif accounting.get("status") == "reservation_retained":
                    failed += 1
                    uncertain_credits += Decimal(latest_budget["per_attempt_reservation_exact"])
                    require(row["status"] == "transport_failure", "uncertain reservation reported as a success")
                else:
                    raise ValueError("unknown reservation-accounting status")
            counts["completed_pilot_model_requests"] += dispatches
            counts["completed_pilot_model_responses"] += sum(
                row.get("status") in ("completed", "policy_failure") for row in ledger)
            require(type(summary.get("model_requests")) is int and summary["model_requests"] == dispatches,
                    "summary model-dispatch count mismatch")
            require(final_budget == latest_budget, "final budget differs from the latest request accounting")
            require(final_budget.get("generation_attempts") == dispatches
                    and final_budget.get("settled_attempts") == settled
                    and final_budget.get("failed_attempts") == failed, "budget attempt counters mismatch")
            attempt_ceiling = final_budget.get("generation_attempt_ceiling")
            require(type(attempt_ceiling) is int and dispatches <= attempt_ceiling <= 96,
                    "invalid budget generation ceiling")
            require(final_budget.get("pending_ticket") is None, "unfinished reservation in completed run")
            require(final_budget.get("api_dollar_spend_authorized") == 0
                    and final_budget.get("api_key_fallback") is False
                    and final_budget.get("credit_purchases") == 0
                    and final_budget.get("reset_redemptions") == 0, "unexpected billing or reset authorization")
            credit_cap = Decimal(final_budget["cap_credit_equivalent_exact"])
            committed = Decimal(final_budget["committed_credit_equivalent_exact"])
            require(credit_cap.is_finite() and 0 <= credit_cap <= 20, "invalid credit-equivalent ceiling")
            require(committed.is_finite() and 0 <= committed <= credit_cap, "credit-equivalent ceiling exceeded")
            require(Decimal(final_budget["settled_credit_equivalent_exact"]) == settled_credits
                    and Decimal(final_budget["uncertain_credit_reservations_exact"]) == uncertain_credits
                    and committed == settled_credits + uncertain_credits, "credit-equivalent totals mismatch")
            total_committed += committed
            if "request_metrics" in summary:
                expected_metrics = [{key: row[key] for key in (
                    "evaluator_id", "status", "latency_seconds", "provider_metadata")} for row in ledger]
                require(summary["request_metrics"] == expected_metrics, "summary request metrics differ from ledger")
        except (OSError, ValueError, TypeError, KeyError, AttributeError, InvalidOperation) as error:
            errors.append(f"{prefix}: {error}")
    if counts["completed_pilot_model_requests"] > 96:
        errors.append("Combined Luna development model dispatches exceed the 96-request tranche")
    if total_committed > 20:
        errors.append("Combined Luna development credit equivalents exceed the 20-credit tranche")
    counts["luna_credit_equivalent_committed"] = str(total_committed)
    return counts, errors


def validate_revision_runs(results: Path) -> tuple[dict, list[str]]:
    """Audit every separate revision run and enforce one combined allocation.

    A named run directory is evidence of an attempted run, even if interrupted;
    missing summaries or ledgers are errors rather than silently omitted usage.
    The initial 96-request/20-credit tranche is checked separately above.
    """
    from audit_revision_run import audit

    errors = []
    counts = {"revision_luna_runs": 0, "revision_luna_validated_runs": 0,
              "revision_luna_request_rows": 0, "completed_revision_model_requests": 0}
    committed = Decimal(0)
    for directory in sorted(results.glob("revision_luna_*")):
        if not directory.is_dir():
            continue
        counts["revision_luna_runs"] += 1
        try:
            evidence = audit(directory)
            if evidence.get("passed") is not True or evidence.get("fake") is not False:
                raise ValueError("revision run must be audited live evidence")
            dispatches = evidence["model_requests"]
            if type(dispatches) is not int or not 0 <= dispatches <= 24:
                raise ValueError("invalid audited model dispatch count")
            cost = (Decimal(evidence["settled_credit_equivalent"])
                    + Decimal(evidence["retained_credit_equivalent"]))
            if not cost.is_finite() or not 0 <= cost <= 12:
                raise ValueError("invalid audited committed credit equivalents")
            counts["revision_luna_validated_runs"] += 1
            counts["revision_luna_request_rows"] += evidence["requests_checked"]
            counts["completed_revision_model_requests"] += dispatches
            committed += cost
        except (OSError, ValueError, TypeError, KeyError, AttributeError, InvalidOperation) as error:
            errors.append(f"{directory.name}: {error}")
    if counts["completed_revision_model_requests"] > 24:
        errors.append("Combined revision Luna model dispatches exceed the separate 24-request allocation")
    if committed > 12:
        errors.append("Combined revision Luna credit equivalents exceed the separate 12-credit allocation")
    counts["revision_credit_equivalent_committed"] = str(committed)
    return counts, errors


def validate_transfer_runs(results: Path) -> tuple[dict, list[str]]:
    """Check the separate fixed allocation, including interrupted run evidence."""
    from audit_transfer_run import audit
    errors = []
    counts = {"transfer_luna_runs": 0, "transfer_luna_validated_runs": 0,
              "transfer_luna_request_rows": 0, "completed_transfer_model_requests": 0}
    committed = Decimal(0)
    for directory in sorted(results.glob("transfer_luna_*")):
        if not directory.is_dir():
            continue
        counts["transfer_luna_runs"] += 1
        try:
            manifest = _strict_json((directory / "manifest.json").read_text(encoding="utf-8"))
            if manifest.get("version") == "transfer_continuation_run_v1":
                from audit_transfer_continuation import audit as audit_continuation
                evidence = audit_continuation(directory)
            else:
                evidence = audit(directory)
            if evidence.get("passed") is not True or evidence.get("fake") is not False:
                raise ValueError("transfer run must be audited live evidence")
            dispatches = evidence["model_requests"]
            cost = Decimal(evidence["settled_credit_equivalent"]) + Decimal(evidence["retained_credit_equivalent"])
            if type(dispatches) is not int or not 0 <= dispatches <= 1536:
                raise ValueError("invalid transfer dispatch count")
            if not cost.is_finite() or not 0 <= cost <= 200:
                raise ValueError("invalid transfer committed credit equivalents")
            counts["transfer_luna_validated_runs"] += 1
            counts["transfer_luna_request_rows"] += evidence["requests_checked"]
            counts["completed_transfer_model_requests"] += dispatches
            committed += cost
        except (OSError, ValueError, TypeError, KeyError, AttributeError, InvalidOperation) as error:
            errors.append(f"{directory.name}: {error}")
    if counts["completed_transfer_model_requests"] > 1536 or committed > 200:
        errors.append("Combined transfer runs exceed the separate 1536-request/200-credit allocation")
    counts["transfer_credit_equivalent_committed"] = str(committed)
    return counts, errors


def validate_transfer_artifacts(results: Path) -> tuple[dict, list[str]]:
    import transfer_study
    import run_transfer_study
    errors, counts = [], {}
    try:
        plan = transfer_study.make_plan()
        run_transfer_study.validate_plan(plan)
        actual = _strict_json((results / "transfer_study_plan.json").read_text(encoding="utf-8"))
        if actual != plan or not plan["protocol_and_wire_audit_present"]:
            errors.append("Transfer plan is stale or missing frozen dependencies")
        controls = []
        for mode in ("optimal", "static_low", "first_visible", "invalid"):
            summary = run_transfer_study.execute([transfer_study.FakeClient(mode) for _ in range(4)])
            controls.append({"mode": mode, **{k: v for k, v in summary.items()
                            if k not in ("rows", "worker_summaries")}})
        expected = {"version": transfer_study.VERSION, "model_requests": 0,
                    "plan_sha256": _canonical_hash(plan), "controls": controls}
        if _strict_json((results / "transfer_study_audit.json").read_text(encoding="utf-8")) != expected:
            errors.append("Transfer fake controls are stale; regenerate the offline audit")
        counts["transfer_planned_cases"] = len(plan["cases"])
        counts["transfer_fake_requests"] = sum(c["request_attempts"] for c in controls)
        counts["transfer_offline_model_requests"] = sum(c["model_requests"] for c in controls)
    except (OSError, ValueError, TypeError, KeyError, AssertionError) as error:
        errors.append(f"Offline transfer validation failed: {error}")
    return counts, errors


def validate_revision_artifacts(results: Path) -> tuple[dict, list[str]]:
    """Regenerate the post-hoc analysis and diagnostic's separate offline controls.

    These counts stay separate from the immutable first Luna allocation: reused
    choices, exact route calculations, plans, and fake calls are not new model
    requests. This does not validate or authorize a future live allocation.
    """
    import revision_analysis
    import revision_diagnostic

    counts, errors = {}, []
    try:
        analysis = revision_analysis.analyze(results / "luna_development_2026-09-19")
        actual = _strict_json((results / "revision_analysis.json").read_text(encoding="utf-8"))
        if actual != json.loads(json.dumps(analysis)):
            errors.append("Post-hoc revision analysis is stale; regenerate it from the unchanged Luna run")
        actual_report = (results / "revision_analysis_report.md").read_text(encoding="utf-8")
        if actual_report != revision_analysis.report(analysis):
            errors.append("Post-hoc revision analysis report is stale; regenerate it")
        if analysis.get("new_model_requests") != 0:
            errors.append("Post-hoc revision analysis must not count model requests")
        counts["revision_posthoc_saved_parent_selections"] = analysis["counts"]["saved_parent_selections"]
        counts["revision_posthoc_population_selections"] = analysis["counts"]["full_population_parent_selections"]
        counts["revision_posthoc_manifest_conditioned_selections"] = analysis["counts"]["manifest_conditioned_parent_selections"]
        counts["revision_posthoc_strict_parent_deficits"] = analysis["counts"]["strict_parent_deficits"]
        counts["revision_posthoc_new_model_requests"] = analysis["new_model_requests"]
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as error:
        errors.append(f"Post-hoc revision analysis validation failed: {error}")

    try:
        plan, fake_audit = revision_diagnostic.make_plan(), revision_diagnostic.fake_audit()
        for filename, expected in (("revision_diagnostic_plan.json", plan),
                                   ("revision_diagnostic_audit.json", fake_audit)):
            actual = _strict_json((results / filename).read_text(encoding="utf-8"))
            if actual != json.loads(json.dumps(expected)):
                errors.append(f"{filename} is stale; regenerate the offline revision diagnostic")
        if (plan.get("split") != "development" or plan.get("heldout_requests") != 0
                or plan.get("model_requests_completed_by_plan") != 0
                or plan.get("realized_routes_sampled") != 0 or fake_audit.get("model_requests") != 0):
            errors.append("Revision diagnostic plan/fake controls must remain unrun development evidence")
        if (plan.get("planned_cases") != len(plan["cases"])
                or len(plan["cases"]) > plan["maximum_model_requests"]):
            errors.append("Revision diagnostic plan case count exceeds its separate request ceiling")
        counts["revision_diagnostic_planned_request_ceiling"] = plan["maximum_model_requests"]
        counts["revision_diagnostic_planned_cases"] = plan["planned_cases"]
        counts["revision_diagnostic_fake_requests"] = fake_audit["fake_requests"]
        counts["revision_diagnostic_model_requests_in_offline_artifacts"] = (
            plan["model_requests_completed_by_plan"] + fake_audit["model_requests"])
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as error:
        errors.append(f"Offline revision diagnostic validation failed: {error}")
    return counts, errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exact-chain-compiler", help="Also rerun the full partition search with this C99 compiler")
    parser.add_argument("--navigation-only", action="store_true",
                        help="Check documentation and catalog only; skip scientific results and source hashes")
    args = parser.parse_args()
    if args.navigation_only and args.exact_chain_compiler:
        parser.error("--navigation-only cannot be combined with --exact-chain-compiler")
    errors = []
    counts = {}
    bibliography = read_bibliography(ROOT / "paper/references.bib")
    counts["bibliography_entries"] = len(bibliography)
    required = ["README.md", "AGENTS.md", "docs/STATUS.md", "docs/EXPERIMENT_PROTOCOL.md",
                "paper/manuscript.md", "paper/outline.md", "paper/claims.csv",
                "provenance/import-manifest.csv", "provenance/SETUP_VALIDATION.md"]
    for name in required:
        if not (ROOT / name).is_file():
            errors.append(f"Missing required document: {name}")

    documents = [ROOT / "README.md", ROOT / "AGENTS.md", ROOT / "HARNESS_CORPUS_README.md"]
    for directory in ["docs", "paper", "research", "provenance", "catalog", "paper-notes", "source-notes", "synthesis", "papers", "experiments", "scripts"]:
        documents.extend((ROOT / directory).rglob("*.md"))
    documents.extend((ROOT / "sources").glob("*.md"))
    documents.append(ROOT / "sources/harness-snapshots/2026-09-16/README.md")
    link_count = 0
    for path in documents:
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8-sig")
        # Code examples can contain citation syntax or bracketed function calls;
        # those are not document links or citations.
        text = re.sub(r"(?ms)^```[^\n]*\n.*?^```[^\n]*(?:\n|$)", "", text)
        text = re.sub(r"`[^`\n]+`", "", text)
        # External source snapshots contain their own upstream-relative links and
        # are deliberately excluded from local-document link validation.
        for target in re.findall(r"(?<!!)\[[^\]]*\]\(([^)]+)\)", text):
            target = target.strip().strip("<>")
            if target.startswith(("http://", "https://", "mailto:", "#", "codex:")):
                continue
            clean = unquote(target.split("#", 1)[0])
            resolved = path.parent / clean
            link_count += 1
            if not inside(resolved) or not resolved.exists():
                errors.append(f"{path.relative_to(ROOT)}: invalid local link {target}")
        if path.is_relative_to(ROOT / "paper"):
            for key in citation_keys(text) - bibliography.keys():
                errors.append(f"{path.relative_to(ROOT)}: unknown citation {key}")
    counts["markdown_documents"] = len(documents)
    counts["local_links"] = link_count

    claims = rows("paper/claims.csv")
    if len({row["claim_id"] for row in claims}) != len(claims):
        errors.append("Duplicate paper claim IDs")
    for row in claims:
        for field in ["claim_id", "claim", "status", "evidence_paths", "limitation"]:
            if not row[field]:
                errors.append(f"{row['claim_id']}: empty {field}")
        for evidence in row["evidence_paths"].split(";"):
            path = ROOT / evidence
            if not inside(path) or not path.is_file():
                errors.append(f"{row['claim_id']}: missing evidence {evidence}")
        for key in filter(None, row["source_keys"].split(";")):
            if key not in bibliography:
                errors.append(f"{row['claim_id']}: unknown source {key}")
    counts["paper_claims"] = len(claims)

    catalog_counts, catalog_errors = validate_experiment_catalog(read_catalog())
    counts.update(catalog_counts)
    errors.extend(catalog_errors)
    if args.navigation_only:
        print(json.dumps({"status": "FAIL" if errors else "PASS", "scope": "navigation-only",
                          "scientific_results_checked": False, "checks": counts, "errors": errors}, indent=2))
        return bool(errors)

    from experiments.dependency_memory.paired_receipts.evidence import verify as verify_paired_receipts
    from experiments.dependency_memory.paired_receipts import (
        prefix_inference, public_handoff, reference_replay, transfer, truncation, witness_capacity,
    )
    try:
        counts.update({"paired_receipts_" + key: value for key, value in verify_paired_receipts().items()})
        counts["paired_receipts_transfer_complete_at_two"] = transfer.verify()
        counts["paired_receipts_reference_round_trips"] = reference_replay.verify()
        counts["paired_receipts_truncation_round_trips"] = truncation.verify()
        counts["paired_receipts_prefix_preimages"] = prefix_inference.verify()
        counts["paired_receipts_witness_families"] = witness_capacity.verify()
        counts["repair_handoff_public_overflow_patches"] = public_handoff.verify()
    except (ValueError, OSError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        errors.append(f"Paired receipt evidence validation failed: {exc}")

    from experiments.dependency_memory.scope_handoff.evidence import verify as verify_scope_handoff
    from experiments.dependency_memory.scope_handoff.timing import verify as verify_two_cut_timing
    from experiments.dependency_memory.scope_handoff.two_bit_evidence import verify as verify_two_bit
    try:
        counts.update({"scope_handoff_" + key: value for key, value in verify_scope_handoff().items()})
        counts["scope_handoff_two_cut_scope_families"] = verify_two_cut_timing()
        counts.update(verify_two_bit())
    except (AssertionError, ValueError, OSError, KeyError, TypeError) as exc:
        errors.append(f"Late-reference handoff evidence validation failed: {exc}")

    from experiments.dependency_memory.handoff_reuse.verification import verify as verify_handoff
    try:
        handoff = verify_handoff()
        counts.update({"handoff_" + key: value for key, value in handoff.items() if key != "prior_audit"})
        counts["handoff_prior_episodes"] = handoff["prior_audit"]["episodes"]
    except (ValueError, OSError, KeyError, TypeError) as exc:
        errors.append(f"Handoff evidence validation failed: {exc}")

    from experiments.dependency_memory.codebase_recovery_model.checks import verify_saved as verify_codebase_recovery
    try:
        checked_recovery = verify_codebase_recovery()
        counts.update({"codebase_recovery_" + key: value for key, value in checked_recovery.items()})
    except (ValueError, OSError, KeyError, TypeError) as exc:
        errors.append(f"Codebase recovery evidence validation failed: {exc}")

    rollback_e0_path = ROOT / "experiments/dependency_memory/results/rollback_e0_2026-10-08"
    if (rollback_e0_path / "summary.json").is_file():
        from verify_rollback_e0 import verify as verify_rollback_e0
        try:
            checked_rollback_e0 = verify_rollback_e0(rollback_e0_path)
            counts.update({"rollback_e0_" + key: value for key, value in checked_rollback_e0.items()})
        except (ValueError, OSError, KeyError, TypeError) as exc:
            errors.append(f"Rollback E0 evidence validation failed: {exc}")

    if (ROOT / "experiments/dependency_memory/results/decision_tools_fresh_2026-11-06/final_gate.json").is_file():
        from verify_fresh_decision_tools import verify as verify_fresh_decision_tools
        try:
            checked_fresh = verify_fresh_decision_tools()
            counts.update({"decision_tools_fresh_" + key: value for key, value in checked_fresh.items()})
        except (ValueError, OSError, KeyError, TypeError) as exc:
            errors.append(f"Fresh decision-tools evidence validation failed: {exc}")

    inventory = rows("catalog/pdf-inventory.csv")
    for row in inventory:
        path = ROOT / row["pdf_path"]
        if not inside(path) or not path.is_file() or sha256(path) != row["sha256"].lower():
            errors.append(f"PDF missing or modified: {row['pdf_path']}")
    counts["pdf_hashes"] = len(inventory)

    manifest = rows("provenance/import-manifest.csv")
    immutable = [row for row in manifest if row["destination_path"].startswith(("sources/harness-snapshots/", "compaction_frontier_v1/"))]
    for row in immutable:
        path = ROOT / row["destination_path"]
        if not inside(path) or not path.is_file() or sha256(path) != row["destination_sha256"]:
            errors.append(f"Imported evidence missing or modified: {row['destination_path']}")
    counts["immutable_import_hashes"] = len(immutable)
    for row in json.loads((ROOT / "provenance/upstream-licenses.json").read_text(encoding="utf-8-sig")):
        path = ROOT / row["path"]
        if not inside(path) or not path.is_file() or sha256(path) != row["sha256"]:
            errors.append(f"Upstream license missing or modified: {row['path']}")

    spec = importlib.util.spec_from_file_location("compatibility", ROOT / "experiments/dependency_memory/compatibility.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    expected_certificate = json.loads(json.dumps(module.certificate()))
    actual_certificate = json.loads((ROOT / "experiments/dependency_memory/results/compatibility_certificate.json").read_text(encoding="utf-8"))
    if expected_certificate != actual_certificate:
        errors.append("Compatibility certificate is stale; regenerate it")
    sys.path.insert(0, str(ROOT / "experiments/dependency_memory"))
    import compatibility_scaling
    expected_scaling = compatibility_scaling.certificate()
    actual_scaling = json.loads((ROOT / "experiments/dependency_memory/results/compatibility_scaling_certificate.json").read_text(encoding="utf-8"))
    if expected_scaling != actual_scaling:
        errors.append("Compatibility scaling certificate is stale; regenerate it")
    counts["scaling_child_codebooks"] = sum(row["codebooks_checked"] for row in expected_scaling["child_codebook_checks"])
    counts["scaling_entropy_assignments"] = expected_scaling["block_entropy_check"]["optimal_branch_assignments_checked"]
    import audit_scaling
    expected_audit = json.loads(json.dumps(audit_scaling.certificate()))
    actual_audit = json.loads((ROOT / "experiments/dependency_memory/results/scaling_audit_certificate.json").read_text(encoding="utf-8"))
    if expected_audit != actual_audit:
        errors.append("Scaling audit certificate is stale; regenerate it")
    counts["audit_signed_assignments"] = expected_audit["signed_majority_assignments"]
    from joint_coding import coding as joint_block_coding
    expected_joint = joint_block_coding.certificate()
    joint_path = ROOT / "experiments/dependency_memory/results/joint_block_certificate.json"
    if json.loads(joint_path.read_text(encoding="utf-8")) != expected_joint:
        errors.append("Joint-block certificate is stale; regenerate it")
    joint_report = ROOT / "experiments/dependency_memory/results/joint_block_report.md"
    if joint_report.read_text(encoding="utf-8") != joint_block_coding.report(expected_joint):
        errors.append("Joint-block report is stale; regenerate it")
    counts["joint_block_witness_outcomes_checked"] = expected_joint["finite_witness"]["outcomes"]
    from experiments.dependency_memory.joint_coding_finite3 import witness as finite_three
    expected_three = json.loads(json.dumps(finite_three.certificate()))
    three_path = ROOT / "experiments/dependency_memory/results/joint_three_block_certificate_2026-10-01.json"
    if json.loads(three_path.read_text(encoding="utf-8")) != expected_three:
        errors.append("Three-block finite witness is stale or its source/discovery binding changed")
    counts["joint_three_block_outcomes_checked"] = expected_three["witness"]["outcomes"]
    counts["joint_three_block_errors"] = expected_three["witness"]["errors"]
    counts["joint_three_block_concatenation_errors"] = expected_three["concatenation_control"]["errors"]
    from experiments.dependency_memory.joint_coding_cover import bounds as three_cover
    expected_cover = json.loads(json.dumps(three_cover.certificate()))
    cover_path = ROOT / "experiments/dependency_memory/results/joint_three_block_cover_2026-10-01.json"
    if json.loads(cover_path.read_text(encoding="utf-8")) != expected_cover:
        errors.append("Restricted three-block cover ingredients or their source binding changed")
    counts["joint_three_block_restricted_lower_errors"] = expected_cover["lower_errors"]
    counts["joint_three_block_cover_columns"] = len(expected_cover["all_4096_column_rewards"])
    counts["joint_three_block_cover_includes_all_decoders"] = expected_cover["covers_arbitrary_final_decoders"]
    from experiments.dependency_memory.joint_coding_complement import cover as complementary_cover
    expected_complement = json.loads(json.dumps(complementary_cover.certificate()))
    complement_path = ROOT / "experiments/dependency_memory/results/joint_three_block_complement_2026-10-01.json"
    if json.loads(complement_path.read_text(encoding="utf-8")) != expected_complement:
        errors.append("Complementary decoder cover witnesses or source binding changed")
    counts["joint_three_block_complementary_lower_errors"] = expected_complement["lower_errors"]
    counts["joint_three_block_complementary_tables_per_block"] = expected_complement["decoder_tables_per_block"]
    counts["joint_three_block_complementary_orbit_cases"] = expected_complement["mixed_orbit_cases"]
    counts["joint_three_block_complementary_columns"] = expected_complement["decision_columns_checked"]
    counts["joint_three_block_complementary_includes_all_decoders"] = expected_complement["covers_arbitrary_final_decoders"]
    from experiments.dependency_memory.joint_coding_general import audit as general_auxiliary, cover as general_cover
    expected_general = json.loads(json.dumps(general_cover.certificate()))
    general_path = ROOT / "experiments/dependency_memory/results/joint_three_block_general_2026-10-01.json"
    if json.loads(general_path.read_text(encoding="utf-8")) != expected_general:
        errors.append("All-decoder finite cover witnesses or source binding changed")
    counts["joint_three_block_all_decoder_lower_errors"] = expected_general["lower_errors"]
    counts["joint_three_block_all_decoder_near_cases"] = expected_general["near_orbit_cases"]
    counts["joint_three_block_all_decoder_columns"] = expected_general["distinct_cost_column_instances"]
    counts["joint_three_block_all_decoder_coverage"] = expected_general["covers_arbitrary_final_decoders"]
    expected_auxiliary = general_auxiliary.certificate()
    if json.loads(general_auxiliary.OUTPUT.read_text(encoding="utf-8")) != expected_auxiliary:
        errors.append("All-decoder auxiliary exploration bytes or independent grading changed")
    counts["joint_three_block_auxiliary_native_outcomes"] = expected_auxiliary["native_outcomes_checked"]
    from joint_coding import decoder_frontier
    expected_frontier = decoder_frontier.certificate()
    frontier_path = ROOT / "experiments/dependency_memory/results/decoder_frontier_certificate.json"
    if json.loads(frontier_path.read_text(encoding="utf-8")) != expected_frontier:
        errors.append("Decoder frontier certificate is stale; regenerate it")
    frontier_report = ROOT / "experiments/dependency_memory/results/decoder_frontier_report.md"
    if frontier_report.read_text(encoding="utf-8") != decoder_frontier.report(expected_frontier):
        errors.append("Decoder frontier report is stale; regenerate it")
    counts["frontier_decoder_tables_checked"] = expected_frontier["decoder_tables_covered"]
    counts["frontier_decoder_orbits_checked"] = expected_frontier["decoder_orbits"]
    from collision_audit import run as collision_audit_run
    expected_collisions = collision_audit_run.certificate()
    collision_path = ROOT / "experiments/dependency_memory/results/collision_audit_certificate.json"
    if json.loads(collision_path.read_text(encoding="utf-8")) != expected_collisions:
        errors.append("Collision audit certificate is stale; regenerate it")
    collision_report = ROOT / "experiments/dependency_memory/results/collision_audit_report.md"
    if collision_report.read_text(encoding="utf-8") != collision_audit_run.report(expected_collisions):
        errors.append("Collision audit report is stale; regenerate it")
    collision_example = ROOT / "experiments/dependency_memory/collision_audit/example.json"
    if json.loads(collision_example.read_text(encoding="utf-8")) != expected_collisions["specifications"][0]:
        errors.append("Collision audit input example is stale; regenerate it")
    counts["collision_audit_constructed_specifications"] = len(expected_collisions["audits"])
    # Use the full package name: this adapter imports its unchanged parent
    # environment rather than copying or modifying historical launch modules.
    sys.path.insert(0, str(ROOT))
    from experiments.dependency_memory.feedback_compaction import run as feedback_run
    expected_feedback = json.loads(json.dumps(feedback_run.certificate()))
    feedback_path = ROOT / "experiments/dependency_memory/results/feedback_compaction_certificate.json"
    if json.loads(feedback_path.read_text(encoding="utf-8")) != expected_feedback:
        errors.append("Feedback compaction certificate is stale; regenerate it")
    feedback_report = ROOT / "experiments/dependency_memory/results/feedback_compaction_report.md"
    if feedback_report.read_text(encoding="utf-8") != feedback_run.report(expected_feedback):
        errors.append("Feedback compaction report is stale; regenerate it")
    counts["feedback_constructed_contracts"] = len(expected_feedback["matrix"])
    counts["feedback_method_contract_checks"] = sum(len(r["arms"]) for r in expected_feedback["matrix"])
    from experiments.dependency_memory.novelty_audit import run as novelty_run
    expected_novelty = json.loads(json.dumps(novelty_run.certificate()))
    novelty_path = ROOT / "experiments/dependency_memory/results/feedback_novelty_certificate.json"
    if json.loads(novelty_path.read_text(encoding="utf-8")) != expected_novelty:
        errors.append("Feedback novelty certificate is stale; regenerate it")
    novelty_report = ROOT / "experiments/dependency_memory/results/feedback_novelty_report.md"
    if novelty_report.read_text(encoding="utf-8") != novelty_run.report(expected_novelty):
        errors.append("Feedback novelty report is stale; regenerate it")
    counts["novelty_strategy_subset_checks"] = expected_novelty["small_strategy_check"]["nonempty_subset_budget_checks"]
    counts["novelty_strategy_coloring_checks"] = expected_novelty["small_strategy_check"]["coloring_checks"]
    counts["novelty_fixture_checks"] = len(expected_novelty["fixture_checks"])
    from experiments.dependency_memory.workflow_replay import run as workflow_replay_run
    expected_replay = json.loads(json.dumps(workflow_replay_run.certificate()))
    replay_path = ROOT / "experiments/dependency_memory/results/workflow_replay_certificate.json"
    if json.loads(replay_path.read_text(encoding="utf-8")) != expected_replay:
        errors.append("Historical workflow replay certificate is stale; regenerate it")
    replay_report = ROOT / "experiments/dependency_memory/results/workflow_replay_report.md"
    if replay_report.read_text(encoding="utf-8") != workflow_replay_run.report(expected_replay):
        errors.append("Historical workflow replay report is stale; regenerate it")
    counts["workflow_replay_historical_records"] = len(expected_replay["records"])
    counts["workflow_replay_constructed_contracts"] = len(expected_replay["matrix"])
    counts["workflow_replay_allowance_frontiers"] = len(expected_replay["frontiers"])
    import run_artifact_workflow
    artifact_rows, artifact_summary, artifact_witness = run_artifact_workflow.diagnostics()
    expected_rows = [{key: str(value) for key, value in row.items()} for row in artifact_rows]
    if expected_rows != rows("experiments/dependency_memory/results/artifact_workflow.csv"):
        errors.append("Artifact workflow CSV is stale; regenerate it")
    for filename, expected in (("artifact_workflow_summary.json", artifact_summary),
                               ("artifact_workflow_witness.json", artifact_witness)):
        actual = json.loads((ROOT / "experiments/dependency_memory/results" / filename).read_text(encoding="utf-8"))
        if actual != json.loads(json.dumps(expected)):
            errors.append(f"{filename} is stale; regenerate it")
    actual_report = (ROOT / "experiments/dependency_memory/results/artifact_workflow_report.md").read_text(encoding="utf-8")
    if actual_report != run_artifact_workflow.report(artifact_summary):
        errors.append("Artifact workflow report is stale; regenerate it")
    counts["artifact_workflow_configurations"] = len(artifact_rows)
    import run_recovery_frontier
    recovery_rows, recovery_grid, recovery_summary = run_recovery_frontier.diagnostics()
    for filename, expected in (("recovery_episodes.csv", recovery_rows), ("recovery_grid.csv", recovery_grid)):
        actual = rows("experiments/dependency_memory/results/" + filename)
        if actual != [{key: str(value) for key, value in row.items()} for row in expected]:
            errors.append(f"{filename} is stale; regenerate it")
    recovery_path = ROOT / "experiments/dependency_memory/results/recovery_frontier_summary.json"
    if json.loads(recovery_path.read_text(encoding="utf-8")) != json.loads(json.dumps(recovery_summary)):
        errors.append("Recovery frontier summary is stale; regenerate it")
    recovery_report = ROOT / "experiments/dependency_memory/results/recovery_frontier_report.md"
    if recovery_report.read_text(encoding="utf-8") != run_recovery_frontier.report(recovery_summary):
        errors.append("Recovery frontier report is stale; regenerate it")
    counts["recovery_executed_episodes"] = len(recovery_rows)
    counts["recovery_exact_configurations"] = len(recovery_grid)
    import pilot_plan
    expected_plan = pilot_plan.build_plan()
    plan_path = ROOT / "experiments/dependency_memory/results/pilot_plan.json"
    if json.loads(plan_path.read_text(encoding="utf-8")) != expected_plan:
        errors.append("Offline pilot plan is stale; regenerate it")
    plan_report = ROOT / "experiments/dependency_memory/results/pilot_calibration_report.md"
    if plan_report.read_text(encoding="utf-8") != pilot_plan.report(expected_plan):
        errors.append("Pilot calibration report is stale; regenerate it")
    counts["planned_pilot_request_ceiling"] = expected_plan["counts"]["total_maximum_model_requests"]
    import audit_heldout_renderers
    try:
        renderer_audit = audit_heldout_renderers.build_audit()
        renderer_path = ROOT / "experiments/dependency_memory/results/heldout_renderer_audit.json"
        if _strict_json(renderer_path.read_text(encoding="utf-8")) != renderer_audit:
            errors.append("Held-out renderer semantics checkpoint is stale; regenerate it")
        renderer_report = ROOT / "experiments/dependency_memory/results/heldout_renderer_report.md"
        if renderer_report.read_text(encoding="utf-8") != audit_heldout_renderers.report(renderer_audit):
            errors.append("Held-out renderer report is stale; regenerate it")
        if renderer_audit["model_requests"] != 0 or renderer_audit["provider_launch_ready"] is not False:
            errors.append("Held-out renderer checkpoint must remain offline-only evidence")
        counts["heldout_renderer_families"] = renderer_audit["counts"]["families"]
        counts["heldout_renderer_clue_entries"] = renderer_audit["counts"]["family_mode_clue_entries"]
        counts["heldout_renderer_unique_serialized_clues"] = renderer_audit["counts"]["unique_serialized_clues"]
        counts["heldout_renderer_semantic_route_checks"] = renderer_audit["counts"]["target_route_checks"]
    except (OSError, ValueError, TypeError, KeyError, AssertionError) as error:
        errors.append(f"Held-out renderer validation failed: {error}")
    luna_counts, luna_errors = validate_luna_runs(ROOT / "experiments/dependency_memory/results")
    counts.update(luna_counts)
    errors.extend(luna_errors)
    revision_run_counts, revision_run_errors = validate_revision_runs(ROOT / "experiments/dependency_memory/results")
    counts.update(revision_run_counts)
    errors.extend(revision_run_errors)
    transfer_run_counts, transfer_run_errors = validate_transfer_runs(ROOT / "experiments/dependency_memory/results")
    counts.update(transfer_run_counts)
    errors.extend(transfer_run_errors)
    counts["all_development_model_requests"] = (counts["completed_pilot_model_requests"]
                                                + counts["completed_revision_model_requests"]
                                                + counts["completed_transfer_model_requests"])
    luna6_directory = ROOT / "experiments/dependency_memory/results/luna6_revision_2026-09-22"
    if (luna6_directory / "analysis.json").is_file():
        try:
            import analyze_luna6_revision
            luna6_report = analyze_luna6_revision.analyze(luna6_directory)
            if json.loads((luna6_directory / "analysis.json").read_text(encoding="utf-8")) != luna6_report:
                errors.append("GPT-6 Luna analysis is stale; regenerate it")
            if (luna6_directory / "report.md").read_text(encoding="utf-8") != analyze_luna6_revision.render(luna6_report):
                errors.append("GPT-6 Luna report is stale; regenerate it")
            counts["luna6_medium_model_requests"] = luna6_report["actual_dispatches"]
            counts["luna6_medium_terminal_decisions"] = len(luna6_report["scores"])
            counts["all_development_model_requests"] += luna6_report["actual_dispatches"]
        except (OSError, ValueError, TypeError, KeyError, AssertionError) as error:
            errors.append(f"GPT-6 Luna saved-evidence audit failed: {error}")
    luna6_combined = ROOT / "experiments/dependency_memory/results/luna6_memory_summary.json"
    if luna6_combined.is_file():
        try:
            import summarize_luna6_studies
            combined = summarize_luna6_studies.summarize()
            if json.loads(luna6_combined.read_text(encoding="utf-8")) != combined:
                errors.append("Combined Luna medium evidence is stale")
            if luna6_combined.with_name("luna6_memory_report.md").read_text(encoding="utf-8") != summarize_luna6_studies.render(combined):
                errors.append("Combined Luna medium report is stale")
            counts["luna6_medium_model_requests"] = combined["actual_model_calls"]
            counts["luna6_medium_followup_requests"] = 24
            counts["luna6_medium_terminal_decisions"] += 16
            counts["all_development_model_requests"] += 24
        except (OSError, ValueError, TypeError, KeyError, AssertionError) as error:
            errors.append(f"Combined Luna medium saved-evidence audit failed: {error}")
    schema_directory = ROOT / "experiments/dependency_memory/results/schema_checks_2026-09-22"
    if (schema_directory / "completion.json").is_file():
        try:
            from experiments.dependency_memory.schema_checks.analyze import analyze as analyze_schema_checks
            evidence = analyze_schema_checks(schema_directory)
            saved = json.loads((schema_directory / "analysis.json").read_text(encoding="utf-8"))
            if saved != evidence:
                raise ValueError("Schema-check saved analysis differs from evidence")
            reconciled = json.loads((schema_directory / "reconciled_summary.json").read_text(encoding="utf-8"))
            if reconciled["analysis_sha256"] != sha256(schema_directory / "analysis.json"):
                raise ValueError("Schema-check reconciliation analysis hash differs")
            if reconciled["calibration_sha256"] != sha256(schema_directory / "local_calibration.json"):
                raise ValueError("Schema-check calibration hash differs")
            if reconciled["prespecified_primary_success"] != evidence["criteria"]["primary_success"]:
                raise ValueError("Schema-check success verdict differs")
            counts["schema_check_model_requests"] = evidence["model_calls"]
            counts["schema_check_terminal_decisions"] = sum(
                row["decisions"] for row in evidence["arm_totals"].values())
        except (OSError, ValueError, TypeError, KeyError, AssertionError) as error:
            errors.append(f"Schema-check study validation failed: {error}")
    transfer_directory = ROOT / "experiments/dependency_memory/results/schema_transfer_2026-09-22"
    if (transfer_directory / "completion.json").is_file():
        try:
            from experiments.dependency_memory.schema_transfer.analyze import analyze as analyze_schema_transfer
            evidence = analyze_schema_transfer(transfer_directory)
            saved = json.loads((transfer_directory / "analysis.json").read_text(encoding="utf-8"))
            if saved != evidence:
                raise ValueError("Schema-transfer saved analysis differs from model and fixture evidence")
            counts["schema_transfer_model_requests"] = evidence["actual_model_calls"]
            counts["schema_transfer_terminal_decisions"] = sum(
                row["decisions"] for row in evidence["arms"].values())
        except (OSError, ValueError, TypeError, KeyError, AssertionError) as error:
            errors.append(f"Schema-transfer study validation failed: {error}")
    cross_record_directory = ROOT / "experiments/dependency_memory/results/cross_record_continuation_2026-09-22"
    if (cross_record_directory / "completion.json").is_file():
        try:
            from experiments.dependency_memory.cross_record_continuation.analyze import analyze as analyze_cross_record
            evidence = analyze_cross_record(cross_record_directory)
            saved = json.loads((cross_record_directory / "analysis.json").read_text(encoding="utf-8"))
            if saved != evidence:
                raise ValueError("Cross-record saved analysis differs from the two call ledgers")
            if evidence["original_primary_criterion"] != "unassessable_due_to_permanent_transport_failure":
                raise ValueError("Interrupted primary criterion was silently restored")
            counts["cross_record_scheduled_requests"] = evidence["scheduled_identities"]
            counts["cross_record_metered_responses"] = (evidence["scheduled_identities"] -
                len(evidence["permanent_missing_identities"]))
            counts["cross_record_complete_paired_futures"] = evidence["fully_measured_paired_futures"]
            counts["cross_record_known_planning_credits"] = evidence["known_settled_model_credits"]
        except (OSError, ValueError, TypeError, KeyError, AssertionError) as error:
            errors.append(f"Cross-record study validation failed: {error}")
    try:
        from experiments.dependency_memory.cross_record_v2.replay import validate_saved as validate_parent_replay
        replay = validate_parent_replay()
        counts["decoder_compatible_replay_parents"] = replay["counts"]["decoder_compatible_admitted_parents"]
        counts["decoder_compatible_replay_owner_pairs"] = replay["counts"]["all_owner_pairs_checked"]
    except (OSError, ValueError, TypeError, KeyError, AssertionError) as error:
        errors.append(f"Decoder-compatibility replay validation failed: {error}")
    try:
        from experiments.dependency_memory.workflow_eval.packet import preflight as workflow_packet_preflight
        packet = workflow_packet_preflight()
        counts["observed_workflow_packet_files"] = packet["locked_files"]
        counts["observed_workflow_development_episodes"] = packet["observed_development_episodes"]
        counts["observed_workflow_evaluation_episodes"] = packet["held_out_evaluation_episodes"]
        counts["observed_workflow_launch_ready"] = packet["launch_ready"]
    except (OSError, ValueError, TypeError, KeyError, AssertionError) as error:
        errors.append(f"Observed workflow evaluation packet validation failed: {error}")
    workflow_live_directory = ROOT / "experiments/dependency_memory/results/workflow_live_2026-09-29"
    if (workflow_live_directory / "completion.json").is_file():
        try:
            from experiments.dependency_memory.workflow_eval_live.analyze import analyze as analyze_workflow_live
            evidence = analyze_workflow_live(workflow_live_directory)
            saved = json.loads((workflow_live_directory / "analysis.json").read_text(encoding="utf-8"))
            if evidence != saved:
                raise ValueError("Observed-workflow saved analysis differs from request/answer replay")
            counts["workflow_live_status"] = evidence["status"]
            counts["workflow_live_model_requests"] = evidence.get("actual_model_calls")
            counts["workflow_live_planning_credits"] = evidence.get("known_planning_credits")
        except (OSError, ValueError, TypeError, KeyError, AssertionError) as error:
            errors.append(f"Observed-workflow live comparison validation failed: {error}")
    executed_workflow_directory = ROOT / "experiments/dependency_memory/results/workflow_executed_2026-09-29"
    if (executed_workflow_directory / "completion.json").is_file():
        try:
            from experiments.dependency_memory.workflow_executed.analyze import analyze as analyze_executed_workflow
            evidence = analyze_executed_workflow(executed_workflow_directory)
            saved = json.loads((executed_workflow_directory / "analysis.json").read_text(encoding="utf-8"))
            if evidence != saved:
                raise ValueError("Executed-workflow saved analysis differs from request/answer replay")
            counts["executed_workflow_status"] = evidence["status"]
            counts["executed_workflow_model_requests"] = evidence.get("actual_model_calls", evidence.get("completion", {}).get("calls"))
            counts["executed_workflow_planning_credits"] = evidence.get("known_planning_credits", evidence.get("completion", {}).get("planning_credits_settled"))
        except (OSError, ValueError, TypeError, KeyError, AssertionError) as error:
            errors.append(f"Executed-workflow live comparison validation failed: {error}")
    executed_continuation_directory = ROOT / "experiments/dependency_memory/results/workflow_executed_continuation_2026-09-29"
    if (executed_continuation_directory / "completion.json").is_file():
        try:
            from experiments.dependency_memory.workflow_executed_continuation.analyze import analyze as analyze_executed_continuation
            evidence = analyze_executed_continuation(executed_continuation_directory)
            saved = json.loads((executed_continuation_directory / "analysis.json").read_text(encoding="utf-8"))
            if evidence != saved:
                raise ValueError("Executed-workflow continuation analysis differs from request/answer replay")
            counts["executed_continuation_status"] = evidence["status"]
            counts["executed_combined_dispatches"] = evidence.get("total_dispatches")
            counts["executed_combined_metered_answers"] = evidence.get("metered_answers")
            counts["executed_combined_known_credits"] = evidence.get("known_planning_credits")
        except (OSError, ValueError, TypeError, KeyError, AssertionError) as error:
            errors.append(f"Executed-workflow continuation validation failed: {error}")
    executed_partial_audit = ROOT / "experiments/dependency_memory/results/workflow_executed_partial_audit.json"
    if executed_partial_audit.is_file():
        try:
            from experiments.dependency_memory.workflow_executed_posthoc.audit import analyze as audit_executed_prefixes
            evidence = audit_executed_prefixes()
            saved = json.loads(executed_partial_audit.read_text(encoding="utf-8"))
            if evidence != saved:
                raise ValueError("Partial executed-workflow audit differs from saved request replay")
            counts["executed_partial_dispatches"] = evidence["dispatches"]
            counts["executed_partial_metered_answers"] = evidence["metered_answers"]
            counts["executed_partial_known_credits"] = evidence["known_planning_credits"]
            counts["executed_partial_unknown_reservations"] = evidence["unknown_reservation_credits"]
        except (OSError, ValueError, TypeError, KeyError, AssertionError) as error:
            errors.append(f"Executed-workflow partial audit validation failed: {error}")
    evidence_use_directory = ROOT / "experiments/dependency_memory/results/evidence_use_2026-10-01"
    if (evidence_use_directory / "analysis.json").is_file():
        try:
            from experiments.dependency_memory.evidence_use import replay as evidence_use_replay
            evidence = evidence_use_replay.analyze()
            saved = json.loads((evidence_use_directory / "analysis.json").read_text(encoding="utf-8"))
            if evidence != saved or evidence_use_replay.report(evidence) != (evidence_use_directory / "report.md").read_text(encoding="utf-8"):
                raise ValueError("Evidence-use audit/report differs from pinned historical replay")
            inputs, _ = evidence_use_replay.observations()
            if evidence_use_replay.witnesses(inputs) != json.loads((evidence_use_directory / "witnesses.json").read_text(encoding="utf-8")):
                raise ValueError("Reduced evidence-use witnesses changed")
            measured = json.loads((evidence_use_directory / "measurement.json").read_text(encoding="utf-8"))
            if (measured["analysis_sha256"] != hashlib.sha256((evidence_use_directory / "analysis.json").read_bytes()).hexdigest()
                    or measured["checks_per_repeat"] != evidence["summary"]["observed_finals"]
                    or type(measured["repeats"]) is not int or measured["repeats"] < 1
                    or any(type(measured[k]) is not int or measured[k] < 0 for k in ("cpu_ns", "wall_ns", "serialized_input_bytes_per_repeat", "serialized_output_bytes_per_repeat"))
                    or measured["price"] is not None or measured["total_cost_claim"] is not False):
                raise ValueError("Evidence-use measurement scope or provenance changed")
            counts["evidence_use_observed_finals"] = evidence["summary"]["observed_finals"]
            counts["evidence_use_wrong_proposals_contradicted"] = evidence["summary"]["wrong_proposals_contradicted"]
            counts["evidence_use_correct_proposals_uncheckable"] = evidence["summary"]["correct_proposals_uncheckable"]
        except (OSError, ValueError, TypeError, KeyError, AssertionError) as error:
            errors.append(f"Evidence-use retrospective validation failed: {error}")
    intake_ledger = ROOT / "experiments/dependency_memory/workflow_intake/ledger.json"
    if intake_ledger.is_file():
        try:
            from experiments.dependency_memory.workflow_intake.packet import validate_registered
            intake = validate_registered()
            counts["single_repository_development_episodes"] = intake["observed_development_episodes"]
            counts["single_repository_observed_commands"] = intake["observed_commands"]
            counts["single_repository_prospective_episodes"] = intake["prospective_evaluation_episodes"]
            counts["single_repository_private_held_out_episodes"] = intake["private_held_out_episodes"]
        except (OSError, ValueError, TypeError, KeyError, AssertionError) as error:
            errors.append(f"Single-repository workflow intake validation failed: {error}")
    workflow_method_directory = ROOT / "experiments/dependency_memory/results/workflow_method_2026-10-01"
    if (workflow_method_directory / "analysis.json").is_file():
        try:
            from experiments.dependency_memory.workflow_prospective import audit as workflow_method_audit
            from experiments.dependency_memory.workflow_prospective.freeze import validate_lock as validate_workflow_method_lock
            counts["workflow_method_locked_files"] = validate_workflow_method_lock()
            method = workflow_method_audit.analyze()
            saved = json.loads((workflow_method_directory / "analysis.json").read_text(encoding="utf-8"))
            if saved != method or (workflow_method_directory / "report.md").read_text(encoding="utf-8") != workflow_method_audit.report(method):
                raise ValueError("Workflow method audit differs from independent replay")
            counts["workflow_method_grader_query_comparisons"] = method["finite"]["grader_query_comparisons"]
            counts["workflow_method_checked_chain_comparisons"] = method["finite"]["two_boundary_state_comparisons"]
            counts["workflow_method_development_parent_needed"] = method["development_screen"]["parent_needed_for_actual_query"]
            counts["workflow_method_provider_generations"] = method["provider_generations"]
        except (OSError, ValueError, TypeError, KeyError, AssertionError) as error:
            errors.append(f"Workflow method audit/freeze validation failed: {error}")
    scope_control_path = ROOT / "experiments/dependency_memory/results/scope_codebook_control_2026-10-01.json"
    if scope_control_path.is_file():
        try:
            from experiments.dependency_memory.scope_codebook_control import analysis as scope_control_analysis
            from experiments.dependency_memory.scope_inference.run import stable as scope_stable
            regenerated = scope_control_analysis()
            saved = json.loads(scope_control_path.read_text(encoding="utf-8"))
            if scope_stable(saved) != scope_stable(regenerated):
                raise ValueError("Fixed-schema control differs from original-program replay")
            counts["scope_codebook_catalog_cases"] = regenerated["catalog_cases"]
            counts["scope_codebook_correct_delayed_queries"] = regenerated["correct"]
            counts["scope_codebook_new_model_calls"] = regenerated["new_model_calls"]
        except (OSError, ValueError, TypeError, KeyError, AssertionError) as error:
            errors.append(f"Scope codebook control failed: {error}")
    scope_v2_path = ROOT / "experiments/dependency_memory/results/scope_luna_v2_2026-10-01"
    if (scope_v2_path / "manifest.json").is_file():
        try:
            from experiments.dependency_memory.scope_inference_v2 import run as scope_v2
            scope_v2.verify(_strict_json((scope_v2_path / "manifest.json").read_text(encoding="utf-8")))
            counts["scope_luna_v2_locked_files"] = len(scope_v2.fingerprints())
            if (scope_v2_path / "analysis.json").is_file():
                saved = _strict_json((scope_v2_path / "analysis.json").read_text(encoding="utf-8"))
                replay, _ = scope_v2.analyze()
                if saved != replay or (scope_v2_path / "report.md").read_text(encoding="utf-8") != scope_v2.report(replay):
                    errors.append("Saved source-only scope model analysis differs from independent replay")
                counts["scope_luna_v2_dispatches"] = replay["provider_dispatches"]
                counts["scope_luna_v2_metered_answers"] = replay["metered_answers"]
                counts["scope_luna_v2_known_planning_credits"] = replay["known_planning_credits"]
                counts["scope_luna_v2_primary_criterion_met"] = replay["primary_criterion_met"]
        except (OSError, ValueError, TypeError, KeyError) as error:
            errors.append("Source-only scope launch/replay validation failed: " + str(error))

    scope_suffix_path = ROOT / "experiments/dependency_memory/results/scope_luna_suffix_2026-10-01"
    if (scope_suffix_path / "manifest.json").is_file():
        try:
            from experiments.dependency_memory.scope_inference_suffix import run as scope_suffix
            scope_suffix.verify(_strict_json((scope_suffix_path / "manifest.json").read_text(encoding="utf-8")))
            counts["scope_luna_suffix_locked_files"] = len(scope_suffix.fingerprints())
            if (scope_suffix_path / "analysis.json").is_file():
                saved = _strict_json((scope_suffix_path / "analysis.json").read_text(encoding="utf-8"))
                replay, _ = scope_suffix.analyze()
                if saved != replay or (scope_suffix_path / "report.md").read_text(encoding="utf-8") != scope_suffix.report(replay):
                    errors.append("Saved never-dispatched scope suffix differs from independent replay")
                counts["scope_luna_combined_dispatches"] = replay["combined_dispatches"]
                counts["scope_luna_combined_metered_answers"] = replay["combined_metered_answers"]
                counts["scope_luna_combined_known_planning_credits"] = replay["combined_known_planning_credits"]
                counts["scope_luna_combined_unknown_reservations"] = replay["combined_unknown_reservations"]
                counts["scope_luna_combined_primary_criterion_met"] = replay["primary_criterion_met"]
        except (OSError, ValueError, TypeError, KeyError) as error:
            errors.append("Source-only scope suffix validation failed: " + str(error))
    from experiments.dependency_memory.scope_static import run as static_scope
    static_path = ROOT / "experiments/dependency_memory/results/scope_static_2026-10-01.json"
    regenerated_static = static_scope.analysis()
    if static_scope.stable(json.loads(static_path.read_text(encoding="utf-8"))) != static_scope.stable(regenerated_static):
        errors.append("Static source-scope control, common-codec replay or source binding changed")
    counts["static_scope_catalog_cases"] = regenerated_static["catalog_cases"]
    counts["static_scope_catalog_disagreements"] = regenerated_static["catalog_disagreements"]
    counts["static_scope_correct_delayed_queries"] = regenerated_static["dispatch_controls"]["static"]["correct"]
    counts["static_scope_new_model_calls"] = regenerated_static["new_model_calls"]
    counts["static_scope_saved_model_contracts_replayed"] = len(regenerated_static["historical_model_contracts_replayed"])

    from experiments.dependency_memory.rate_spectrum import certificate as rate_spectrum
    regenerated_spectrum = rate_spectrum.certificate()
    if json.loads(rate_spectrum.OUTPUT.read_text(encoding="utf-8")) != regenerated_spectrum:
        errors.append("Parent-rate spectrum, support-transition algebra or source bindings changed")
    counts["rate_spectrum_support_points"] = regenerated_spectrum["support_points"]
    counts["rate_spectrum_tables_per_point"] = regenerated_spectrum["decoder_tables_per_point"]
    counts["rate_spectrum_orbit_point_checks"] = regenerated_spectrum["orbit_point_checks"]
    counts["rate_spectrum_complete_unrestricted_curve_claimed"] = regenerated_spectrum["complete_all_rate_unrestricted_curve_claimed"]
    counts["rate_spectrum_new_model_calls"] = regenerated_spectrum["new_model_calls"]

    from experiments.dependency_memory.decoder_completion import certificate as decoder_completion
    regenerated_completion = decoder_completion.certificate()
    if json.loads(decoder_completion.OUTPUT.read_text(encoding="utf-8")) != regenerated_completion:
        errors.append("Complementary completion, whole-code scores or source bindings changed")
    counts["decoder_completion_branch_cases"] = regenerated_completion["branch_checks"]["branch_policy_cases"]
    counts["decoder_completion_whole_code_routes"] = regenerated_completion["whole_code_routes_executed"]
    counts["decoder_completion_comp_orbits"] = regenerated_completion["complementary_orbits_per_block"]
    counts["decoder_completion_biased_error"] = regenerated_completion["biased_counterexample"]["minimum_complementary_error"]
    counts["decoder_completion_unrestricted_optimum_reduction"] = regenerated_completion["unrestricted_optimum_equals_complementary_optimum"]
    counts["decoder_completion_new_model_calls"] = regenerated_completion["new_model_calls"]

    from experiments.dependency_memory.rate_curve import certificate as rate_curve
    regenerated_curve = rate_curve.certificate()
    if json.loads(rate_curve.OUTPUT.read_text(encoding="utf-8")) != regenerated_curve:
        errors.append("Unrestricted rate-curve polynomial cover or source bindings changed")
    counts["rate_curve_comparison_polynomials"] = regenerated_curve["distinct_comparison_polynomials"]
    counts["rate_curve_column_interval_cases"] = regenerated_curve["column_interval_cases"]
    counts["rate_curve_integer_coefficients"] = regenerated_curve["transformed_integer_coefficients_checked"]
    counts["rate_curve_all_positive_slopes"] = regenerated_curve["strict_other_family_dominance"]
    counts["rate_curve_complete_unrestricted_curve"] = regenerated_curve["full_unrestricted_asymptotic_curve_characterized"]
    counts["rate_curve_new_model_calls"] = regenerated_curve["new_model_calls"]

    from experiments.dependency_memory.trellis_coding import certificate as trellis_coding
    regenerated_trellis = trellis_coding.certificate()
    if json.loads(trellis_coding.OUTPUT.read_text(encoding="utf-8")) != regenerated_trellis:
        errors.append("Finite trellis witness, product controls or source bindings changed")
    counts["trellis_coding_four_block_errors"] = regenerated_trellis["finite_results"][-1]["errors"]
    counts["trellis_coding_actor_routes"] = regenerated_trellis["actor_query_routes_executed"]
    counts["trellis_coding_packed_public_labels"] = regenerated_trellis["packed_public_label_bytes"]
    counts["trellis_coding_new_model_calls"] = regenerated_trellis["new_model_calls"]

    from experiments.dependency_memory.conditional_coding import certificate as conditional_coding
    regenerated_conditional = conditional_coding.certificate()
    if json.loads(conditional_coding.OUTPUT.read_text(encoding="utf-8")) != regenerated_conditional:
        errors.append("Conditional six-block code, component locality or provenance changed")
    counts["conditional_coding_six_block_errors"] = regenerated_conditional["six_block"]["errors"]
    counts["conditional_coding_component_errors"] = regenerated_conditional["component"]["errors"]
    counts["conditional_coding_component_max_single_word_gain"] = regenerated_conditional["component_all_single_word_replacements"]["maximum_gain"]
    counts["conditional_coding_physical_actor_queries"] = regenerated_conditional["six_block"]["physical_actor_query_calls"]
    counts["conditional_coding_weighted_outcomes"] = regenerated_conditional["six_block"]["weighted_actor_outcomes"]
    counts["conditional_coding_public_payload_bytes"] = regenerated_conditional["public_label_payload_bytes"]
    counts["conditional_coding_new_model_calls"] = regenerated_conditional["new_model_calls"]

    from experiments.dependency_memory.query_weighting import certificate as query_weighting
    regenerated_weighting = query_weighting.certificate()
    if json.loads(query_weighting.OUTPUT.read_text(encoding="utf-8")) != regenerated_weighting:
        errors.append("Query-prior curve, allocation/timing controls or provenance changed")
    counts["query_prior_finite_segments"] = len(regenerated_weighting["finite_known_prior_curve"]["segments"])
    counts["query_prior_asymptotic_points"] = len(regenerated_weighting["known_prior_asymptotic_characterization"]["exact_numeric_support_points"])
    counts["query_prior_physical_final_queries"] = regenerated_weighting["routing_checks"]["source_free_final_query_checks"]
    counts["query_prior_extra_orientation_bits"] = regenerated_weighting["opposite_orientation_pair"]["balanced_pair_extra_orientation_instance_bits"]
    counts["query_prior_public_payload_bytes"] = regenerated_weighting["opposite_orientation_pair"]["public_label_payload_bytes"]
    counts["query_prior_early_class_error"] = regenerated_weighting["early_realized_class"]["error"]
    counts["query_prior_source_bindings"] = len(regenerated_weighting["source_sha256"])
    counts["query_prior_new_model_calls"] = regenerated_weighting["new_model_calls"]
    counts["query_prior_new_natural_episodes"] = regenerated_weighting["new_natural_episodes"]

    from experiments.dependency_memory.entropy_coding import certificate as entropy_coding
    regenerated_entropy = entropy_coding.certificate()
    if json.loads(entropy_coding.OUTPUT.read_text(encoding="utf-8")) != regenerated_entropy:
        errors.append("Hard-cap entropy code, conditional overflow bounds or provenance changed")
    counts["entropy_coding_finite_bounds"] = len(regenerated_entropy["finite_bounds"])
    counts["entropy_coding_small_actor_queries"] = regenerated_entropy["small_physical_final_queries"]
    counts["entropy_coding_large_diagnostic_queries"] = regenerated_entropy["large_diagnostic_physical_final_queries"]
    counts["entropy_coding_public_payload_bytes"] = regenerated_entropy["public_label_probability_payload_bytes"]
    counts["entropy_coding_charged_flag_bits"] = regenerated_entropy["flag_bits_charged_inside_parent"]
    counts["entropy_coding_source_bindings"] = len(regenerated_entropy["source_sha256"])
    counts["entropy_coding_limit_enclosure"] = regenerated_entropy["asymptotic"]["implemented_entropy_schedule_error_limit_enclosure"]
    counts["entropy_coding_large_population_enumerated"] = regenerated_entropy["large_uniform_source_populations_enumerated"]
    counts["entropy_coding_new_model_calls"] = regenerated_entropy["new_model_calls"]
    counts["entropy_coding_new_natural_episodes"] = regenerated_entropy["new_natural_episodes"]

    from experiments.dependency_memory.tie_coding import certificate as tie_coding
    regenerated_ties = tie_coding.certificate()
    if json.loads(tie_coding.OUTPUT.read_text(encoding="utf-8")) != regenerated_ties:
        errors.append("Coordinated tie code, cover/entropy deductions or tail bounds changed")
    counts["tie_coding_finite_margin_designs"] = len(regenerated_ties["finite_bounds"])
    counts["tie_coding_literal_quantizer_queries"] = regenerated_ties["literal_quantizer_physical_final_queries"]
    counts["tie_coding_small_arithmetic_queries"] = regenerated_ties["small_arithmetic_physical_final_queries"]
    counts["tie_coding_large_diagnostic_queries"] = regenerated_ties["large_diagnostic_physical_final_queries"]
    counts["tie_coding_fixed_eight_limit"] = regenerated_ties["fixed_group_limits"][-1]["actual_fixed_group_code_limit"]
    counts["tie_coding_growing_family_limit"] = regenerated_ties["growing_family"]["actual_growing_group_code_limit"]
    counts["tie_coding_public_fixed_payload_bytes"] = regenerated_ties["fixed_eight_packed_public_payload_bytes"]
    counts["tie_coding_charged_flag_bits"] = regenerated_ties["charged_parent_flag_bits"]
    counts["tie_coding_source_bindings"] = len(regenerated_ties["source_sha256"])
    counts["tie_coding_large_population_enumerated"] = regenerated_ties["large_source_populations_enumerated"]
    counts["tie_coding_new_model_calls"] = regenerated_ties["new_model_calls"]
    counts["tie_coding_new_natural_episodes"] = regenerated_ties["new_natural_episodes"]

    from experiments.dependency_memory.greedy_coding import certificate as greedy_coding
    regenerated_greedy = greedy_coding.certificate()
    if json.loads(greedy_coding.OUTPUT.read_text(encoding="utf-8")) != regenerated_greedy:
        errors.append("Deterministic distortion-cover code or convergence ingredients changed")
    counts["greedy_coding_small_distances"] = sum(r["all_source_candidate_distances_checked"] for r in regenerated_greedy["finite_design_checks"])
    counts["greedy_coding_small_greedy_choices"] = sum(r["greedy_choices"] for r in regenerated_greedy["finite_design_checks"])
    counts["greedy_coding_small_actor_queries"] = regenerated_greedy["small_physical_final_queries"]
    counts["greedy_coding_constructed_queries"] = regenerated_greedy["constructed_diagnostic_queries"]
    counts["greedy_coding_analytic_proximity_bounds"] = len(regenerated_greedy["analytic_proximity_bounds"])
    counts["greedy_coding_proved_actual_limit"] = regenerated_greedy["family"]["proved_actual_limit"]
    counts["greedy_coding_source_bindings"] = len(regenerated_greedy["source_sha256"])
    counts["greedy_coding_large_books_built"] = regenerated_greedy["large_codebooks_built"]
    counts["greedy_coding_new_model_calls"] = regenerated_greedy["new_model_calls"]
    counts["greedy_coding_new_natural_episodes"] = regenerated_greedy["new_natural_episodes"]

    from experiments.dependency_memory.weighted_overflow import certificate as weighted_overflow
    regenerated_weighted = weighted_overflow.certificate()
    if json.loads(weighted_overflow.OUTPUT.read_text(encoding="utf-8")) != regenerated_weighted:
        errors.append("Loss-weighted overflow, finite allocations or retained quantizer controls changed")
    counts["weighted_overflow_discovery_starts"] = regenerated_weighted["discovery"]["starts_independently_graded"]
    counts["weighted_overflow_source_assignments"] = regenerated_weighted["discovery"]["uniform_group_sources_graded"]
    counts["weighted_overflow_interpolation_pairs"] = regenerated_weighted["discovery"]["interpolation_pairs_lower_bounded"]
    counts["weighted_overflow_old_margin_plans"] = len(regenerated_weighted["forty_old_margin_plans_with_new_bounds"])
    counts["weighted_overflow_full_allocation_minima"] = len(regenerated_weighted["forty_full_allocation_bound_minima"])
    counts["weighted_overflow_small_actor_queries"] = regenerated_weighted["small_physical_final_queries"]
    counts["weighted_overflow_large_diagnostic_queries"] = regenerated_weighted["large_diagnostic_queries"]
    counts["weighted_overflow_at_768"] = regenerated_weighted["selected_finite_codes"][3]["error_upper"]
    counts["weighted_overflow_at_12288"] = regenerated_weighted["selected_finite_codes"][-1]["error_upper"]
    counts["weighted_overflow_public_payload_bytes"] = regenerated_weighted["deployed_fixed_eight_table_bytes"]
    counts["weighted_overflow_source_bindings"] = len(regenerated_weighted["source_sha256"])
    counts["weighted_overflow_local_actor_samples"] = len(regenerated_weighted["local_timing_samples"]["constructed_actors"])
    counts["weighted_overflow_large_population_enumerated"] = regenerated_weighted["large_uniform_source_populations_enumerated"]
    counts["weighted_overflow_new_model_calls"] = regenerated_weighted["new_model_calls"]
    counts["weighted_overflow_new_natural_episodes"] = regenerated_weighted["new_natural_episodes"]

    from experiments.dependency_memory.priced_coding import certificate as priced_coding
    regenerated_priced = priced_coding.certificate()
    if json.loads(priced_coding.OUTPUT.read_text(encoding="utf-8")) != regenerated_priced:
        errors.append("Exact-priced code, complete minimum records or resource accounting changed")
    counts["priced_coding_starts"] = regenerated_priced["discovery"]["starts"]
    counts["priced_coding_full_source_assignments"] = regenerated_priced["discovery"]["complete_uniform_source_assignments"]
    counts["priced_coding_independent_minimum_mismatches"] = regenerated_priced["discovery"]["independent_full_minimum_mismatches"]
    counts["priced_coding_native_price_comparisons"] = regenerated_priced["discovery"]["recorded_native_price_comparisons"]
    counts["priced_coding_tensor_comparisons"] = regenerated_priced["discovery"]["independent_tensor_comparisons"]
    counts["priced_coding_allocation_minima"] = len(regenerated_priced["fixed_selected_book_all_five_degree_plans"])+sum(len(r["plans"]) for r in regenerated_priced["all_ten_target_finite_comparisons"])
    counts["priced_coding_at_12288"] = regenerated_priced["selected_finite_codes"][-1]["error_upper"]
    counts["priced_coding_actual_named_C74_improvements"] = sum(r["upper_below_named_C74_base"] for r in regenerated_priced["selected_finite_codes"])
    counts["priced_coding_actor_payload_bytes"] = regenerated_priced["public_packed_payload_bytes"]
    counts["priced_coding_inclusive_payload_bytes"] = regenerated_priced["public_planner_inclusive_packed_bytes"]
    counts["priced_coding_separate_actual_limit"] = regenerated_priced["separate_slack_family_actual_limit"]
    counts["priced_coding_small_actor_queries"] = regenerated_priced["small_physical_final_queries"]
    counts["priced_coding_constructed_queries"] = regenerated_priced["large_physical_final_queries"]
    counts["priced_coding_source_bindings"] = len(regenerated_priced["source_sha256"])
    counts["priced_coding_new_model_calls"] = regenerated_priced["new_model_calls"]
    counts["priced_coding_new_natural_episodes"] = regenerated_priced["new_natural_episodes"]

    import run_development_pilot
    fake_audit = run_development_pilot.offline_audit()
    fake_path = ROOT / "experiments/dependency_memory/results/development_pilot_audit.json"
    if json.loads(fake_path.read_text(encoding="utf-8")) != fake_audit:
        errors.append("Development fake-client audit is stale; regenerate it")
    counts["development_fake_requests"] = sum(r["fake_request_attempts"] for r in fake_audit["controls"])
    revision_counts, revision_errors = validate_revision_artifacts(ROOT / "experiments/dependency_memory/results")
    counts.update(revision_counts)
    errors.extend(revision_errors)
    transfer_counts, transfer_errors = validate_transfer_artifacts(ROOT / "experiments/dependency_memory/results")
    counts.update(transfer_counts)
    errors.extend(transfer_errors)
    import exact_chain
    chain_path = ROOT / "experiments/dependency_memory/results/exact_chain_certificate.json"
    chain = json.loads(chain_path.read_text(encoding="utf-8"))
    if chain.get("native_source_sha256") != hashlib.sha256(exact_chain.NATIVE_SOURCE.encode()).hexdigest():
        errors.append("Exact-chain native source changed; rerun the exhaustive search")
    raw_chain = {"partitions": chain["partitions"], "best_gain": chain["best_gain"],
                 "gain_histogram": {int(k): v for k, v in chain["gain_histogram"].items()},
                 "witness_masks": tuple(chain["witness"]["parent_masks"])}
    checked_chain = json.loads(json.dumps(exact_chain.certificate(raw_chain)))
    if any(chain.get(key) != value for key, value in checked_chain.items()):
        errors.append("Exact-chain certificate disagrees with count/objective/witness checks")
    # The normal offline check grades all witness outcomes and checks the search
    # digest/count. It does NOT rerun 171 million partitions or require a compiler.
    counts["exact_chain_partitions_recorded"] = chain["partitions"]
    counts["exact_chain_witness_outcomes_checked"] = checked_chain["outcomes"]
    counts["exact_chain_full_search_rerun"] = False
    if args.exact_chain_compiler:
        try:
            fresh_chain = json.loads(json.dumps(exact_chain.certificate(
                exact_chain.search_native(args.exact_chain_compiler))))
            # Search time and compiler metadata may vary. Scientific outputs,
            # the complete histogram, and the deterministic witness must match.
            compare_keys = set(checked_chain) | {"native_source_sha256"}
            if any(chain.get(key) != fresh_chain.get(key) for key in compare_keys):
                errors.append("Full exact-chain rerun disagrees with the committed certificate")
            counts["exact_chain_full_search_rerun"] = True
        except (ValueError, OSError, subprocess.CalledProcessError) as exc:
            errors.append(f"Could not complete exact-chain rerun: {exc}")
    import experiment
    frontier, disclosure, workflow, example_events, summary = experiment.diagnostics()
    for filename, expected in (("exact_frontier.csv", frontier), ("disclosure_timing.csv", disclosure),
                               ("workflow_retention.csv", workflow)):
        actual = rows("experiments/dependency_memory/results/" + filename)
        if actual != [{key: str(value) for key, value in row.items()} for row in expected]:
            errors.append(f"{filename} is stale; regenerate it")
    for filename, expected in (("example_events.json", example_events), ("summary.json", summary)):
        actual = json.loads((ROOT / "experiments/dependency_memory/results" / filename).read_text(encoding="utf-8"))
        if actual != expected:
            errors.append(f"{filename} is stale; regenerate it")
    counts["exact_frontier_rows_regenerated"] = len(frontier)
    counts["disclosure_rows_regenerated"] = len(disclosure)
    counts["compatibility_assignments"] = expected_certificate["branch_code_assignments_examined"]
    counts["workflow_configurations"] = len(workflow)

    from experiments.dependency_memory.repair_check_pilot.verify import verify as verify_repair_check_pilot
    from experiments.dependency_memory.repair_check_pilot.complete import compile_result as repair_check_results
    from experiments.dependency_memory.repair_check_pilot.patch_selection import verify as verify_patch_selection
    try:
        counts.update({"repair_check_pilot_"+k:v for k,v in verify_repair_check_pilot().items()})
        combined = repair_check_results()
        if combined != json.loads((ROOT / "experiments/dependency_memory/results/repair_check_pilot_2026-11-23/all-results.json").read_bytes()):
            errors.append("Combined handoff, correction and conflict results differ from the saved evidence")
        counts["repair_check_all_model_calls"] = combined["total_model_calls"]
        counts["repair_check_regraded_submissions"] = combined["repeated_genuine_submissions"]
        counts["repair_check_patch_selection_distinct_issues"] = verify_patch_selection()
    except (ValueError, OSError, KeyError, TypeError) as exc:
        errors.append(f"Public repair-check pilot validation failed: {exc}")

    from scripts.audit_trace_repair import verify as verify_trace_repair
    try:
        counts.update({"trace_repair_" + k: v for k, v in verify_trace_repair().items()})
    except (ValueError, OSError, KeyError, TypeError) as exc:
        errors.append(f"Live trace repair validation failed: {exc}")

    from experiments.dependency_memory.issue_checks.analysis import verify as verify_issue_checks
    try:
        check_study = verify_issue_checks()
        counts["issue_checks_historical"] = check_study["summary"]["primary_historical"]["totals"]
        counts["issue_checks_indistinguishable_failures"] = len(check_study["handoff"]["matching_but_failing_upstream"])
    except (ValueError, OSError, KeyError, TypeError) as exc:
        errors.append(f"Issue-derived acceptance check validation failed: {exc}")

    from experiments.dependency_memory.review_editors.analysis import verify as verify_review_editors
    from experiments.dependency_memory.review_editors.compatibility import verify as verify_exception_details
    from experiments.dependency_memory.review_editors.candidate import verify as verify_export
    from experiments.dependency_memory.review_editors.atlas import verify as verify_atlas
    from experiments.dependency_memory.issue_checks.replay import load_record as read_grade
    try:
        editor_study = verify_review_editors()
        counts["networkx_review_editor_submissions"] = editor_study["assigned"]
        counts["networkx_review_editor_matching_case_replays"] = editor_study["matching_replay_case_verdicts"]
        counts["networkx_offline_exception_interventions"] = verify_exception_details()
        counts["networkx_exported_patch"] = verify_export(read_grade(
            ROOT / "experiments/dependency_memory/results/review_editors_2026-11-24/export-check.json.gz"))
        counts["networkx_exported_patch_atlas"] = verify_atlas(read_grade(
            ROOT / "experiments/dependency_memory/results/review_editors_2026-11-24/atlas.json.gz"))
    except (ValueError, OSError, KeyError, TypeError) as exc:
        errors.append(f"NetworkX review editor validation failed: {exc}")

    from experiments.dependency_memory.review_transfer.analysis import verify as verify_review_transfer
    from experiments.dependency_memory.review_transfer.grid import summarize as formatting_grid_summary
    from experiments.dependency_memory.review_transfer.repeat import verify as verify_reapplied_transfer
    from experiments.dependency_memory.review_transfer.unit_power import verify as verify_reciprocal_control
    try:
        transfer = verify_review_transfer()
        counts["review_transfer_screened_prs"] = transfer["screen"]["prs"]
        counts["review_transfer_distinct_editor_threads"] = transfer["distinct_editor_threads"]
        grid = formatting_grid_summary()
        saved = ROOT / "experiments/dependency_memory/results/review_transfer_2026-11-24/grid-summary.json"
        if grid != json.loads(saved.read_bytes()):
            errors.append("Formatting grid summary differs from per-method input outcomes")
        counts["review_transfer_grid_cases_per_method"] = 48
        counts["review_transfer_reapplied_methods"] = verify_reapplied_transfer()
        counts["review_transfer_reciprocal_control"] = verify_reciprocal_control()
    except (AssertionError, ValueError, OSError, KeyError, TypeError) as exc:
        errors.append(f"Review transfer evidence differs from the archived records: {exc}")

    from experiments.dependency_memory.review_examples.analysis import verify as verify_review_examples
    from experiments.dependency_memory.review_examples.common import OUT as review_examples_dir
    from experiments.dependency_memory.review_examples.gate import table as review_example_gate
    from experiments.dependency_memory.review_examples.restore import verify as verify_review_parents
    from experiments.dependency_memory.review_examples.repair import summarize as review_repair_summary
    from experiments.dependency_memory.review_examples.previous_fix import verify as verify_wider_reciprocal_fix
    try:
        examples = verify_review_examples()
        counts["historical_example_editor_sessions"] = examples["distinct_editors"]
        counts["historical_example_primary_passes"] = {
            case: {arm: row["counts"].get("primary", 0) for arm, row in study["arms"].items()}
            for case, study in examples["cases"].items()
        }
        assert review_example_gate() == json.loads((review_examples_dir / "gate.json").read_bytes())
        counts["historical_example_parent_restorations"] = verify_review_parents()
        second_edit = review_repair_summary()
        assert second_edit == json.loads((review_examples_dir / "repair/summary.json").read_bytes())
        counts["historical_example_second_edit_sessions"] = second_edit["distinct_editors"]
        counts["historical_example_previous_fix_wider_misses"] = verify_wider_reciprocal_fix()
        controls = json.loads((review_examples_dir / "controls.json").read_bytes())
        full_revisions = json.loads((review_examples_dir / "whole-revision.json").read_bytes())
        for case, entry in controls.items():
            reference = entry["runs"][entry["labels"]["next"]]
            outputs = reference["outputs"]
            assert full_revisions[case]["values"] == outputs["primary"] + outputs["extension"] + outputs["examples"]
            assert full_revisions[case]["revised_test"] == reference["revised"]
    except (AssertionError, ValueError, OSError, KeyError, TypeError) as exc:
        errors.append(f"Historical-example study differs from its frozen evidence: {exc}")

    from experiments.dependency_memory.review_paths import audit as review_clock_audit, comparison, mentions, trees
    from experiments.dependency_memory.review_paths.records import OUT as path_evidence
    try:
        path_results = comparison.verify()
        counts["review_path_cases"] = {p:path_results[p]["totals"]["cases"] for p in ("february","june")}
        counts["review_path_tree_checks"] = [trees.verify(d) for d in (path_evidence,path_evidence/"june")]
        counts["review_path_literal_evidence"] = mentions.verify()["periods"]
        counts["review_path_clock_recount"] = review_clock_audit.verify()
    except (AssertionError, ValueError, OSError, KeyError, TypeError) as exc:
        errors.append(f"Review file-opening evidence failed to reconcile: {exc}")

    print(json.dumps({"status": "FAIL" if errors else "PASS", "checks": counts, "errors": errors}, indent=2))
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())

"""One command surface for HumanLean."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .banned import check as check_banned
from .comparator import compare_files
from .falsify import CHECKS
from .graph import affected_claims
from .provenance import check_manifest, render_manifest, request_swh_save, stamp, swhid_record, verify_ots, verify_tsr, write_manifest
from .replay import compare_to_lean
from .taxonomy_data import ENTRIES, coverage_for, emit
from .toolchain import check_pin, is_known_unsound
from .util import ROOT


def _line(status: str, name: str, detail: str) -> str:
    return f"{status:8}  {name}: {detail}"


def cmd_falsify(claim: str | None) -> int:
    names = [claim] if claim else list(CHECKS)
    bad = 0
    for name in names:
        ok, detail = CHECKS[name]()
        print(_line("ok" if ok else "failed", name, detail))
        bad += not ok
    return 1 if bad else 0


def cmd_fermat() -> int:
    f5 = 2**32 + 1
    product = 641 * 6700417
    composite_33 = (2**5 + 1 == 33) and (33 == 3 * 11)
    ok = composite_33 and product == f5
    print(f"2^5+1 = {2**5+1} = 3*11, and it is not a Fermat number")
    print(f"F5 = 2^32+1 = {f5} = 641*6700417 = {product}")
    print("Euler 1732 attribution: agent-asserted, not API-verified")
    return 0 if ok else 1


def cmd_verify(run_lake: bool) -> int:
    rows = []

    def add(ok: bool | str, name: str, detail: str):
        if ok is True:
            status = "verified"
        elif ok is False:
            status = "failed"
        else:
            status = ok
        rows.append((status, name, detail))

    ok, detail = check_banned()
    add(ok, "banned-tokens", detail)
    ok, detail = check_pin()
    add(ok, "toolchain-pin", detail)
    ids = [e["id"] for e in ENTRIES]
    for cid in ("arith-double", "comb-pigeon", "cond-checked", "collatz-cycle-bound"):
        data = json.loads((ROOT / "claims" / cid / "taxonomy.json").read_text())
        got = data["classes"]
        missing = [i for i in ids if i not in got]
        add(not missing, f"taxonomy:{cid}", "complete" if not missing else "missing " + ",".join(missing[:8]))
        # survived rows must carry a check
        bad = [
            i for i, row in got.items()
            if row["status"] == "survived" and not row.get("check")
            or row["status"] == "not_applicable" and not row.get("reason")
            or row["status"] == "open" and not row.get("note")
        ]
        add(not bad, f"taxonomy-shape:{cid}", "ok" if not bad else ",".join(bad[:6]))
    ok, detail = compare_files(
        ROOT / "PalomarChallenge.lean",
        ROOT / "PalomarSolution.lean",
        [
            "HumanLean.Challenge.double_add",
            "HumanLean.Challenge.two_plus_two",
            "HumanLean.Challenge.pigeon",
            "HumanLean.Challenge.pigeon_fun",
            "HumanLean.Challenge.at_bound",
        ],
    )
    add(ok, "comparator", detail)
    ok, detail = compare_files(
        ROOT / "claims/collatz-cycle-bound/Challenge.lean",
        ROOT / "vendor/collatz-contfrac/atlas-lean/FormalAtlas/CollatzContFrac.lean",
        [
            "FormalAtlas.collatz_nontrivial_cycle_odd_steps_ge_971_cf",
            "FormalAtlas.collatz_nontrivial_cycle_odd_steps_ge_of_barina",
        ],
    )
    add(ok, "comparator:collatz", detail)
    for name, fn in CHECKS.items():
        ok, detail = fn()
        add(ok, f"falsify:{name}", detail)
    reports = compare_to_lean()
    add(all(r["agree"] for r in reports), "replay", "four anchors agree" if all(r["agree"] for r in reports) else "disagreement")
    barina = affected_claims({"source:barina-2025"})
    add("claim:collatz-971" not in barina and "claim:collatz-barina" in barina, "blast:barina", ",".join(barina))
    lemma = affected_claims({"lemma:elements-gt-2pow18"})
    add("claim:collatz-971" in lemma and "claim:collatz-barina" not in lemma, "blast:2^18-lemma", ",".join(lemma))
    add(not is_known_unsound("leanprover/lean4:v4.35.0")[0], "refuse-unsound", "v4.35.0 kept")
    add(is_known_unsound("leanprover/lean4:v4.32.1")[0], "refuse-4.32.1", "refused")
    add(is_known_unsound("leanprover/lean4:4.34.0-nightly-2026-07-27")[0], "refuse-nightly-14576", "refused")
    lex = (ROOT / "docs/source/ALEX_DISPROOF_LEXICON.txt").read_bytes()
    import hashlib
    digest = hashlib.sha256(lex).hexdigest()
    expected = "2ecd7a3e3056f52cecef02bba8cdd8d6e96adac4824dd97f28541ddc8c68eda8"
    add(digest == expected, "lexicon-bytes", digest)
    tax = json.loads((ROOT / "attacks/taxonomy.json").read_text())
    add(tax.get("source_sha256") == digest and tax.get("source", "").endswith("ALEX_DISPROOF_LEXICON.txt"), "taxonomy-source", tax.get("source_sha256", "")[:16])
    add(b"condensed, exact text pending" not in lex, "lexicon-label", "no pending-condensation label")
    if run_lake:
        from .kernels import six_for_collatz, six_for_root
        for row in six_for_root():
            add(row["status"] if row["status"] != "verified" else True, "kernel:" + row["name"], row["detail"][:180])
        for row in six_for_collatz():
            add(row["status"] if row["status"] != "verified" else True, "collatz-kernel:" + row["name"], row["detail"][:180])
        from .kernels import lake_build
        ok, detail = lake_build(ROOT / "bounty")
        add(ok, "bounty-build", detail.splitlines()[-1] if detail else "ok")
    man = ROOT / "MANIFEST.sha256"
    if man.exists():
        ok, detail = check_manifest()
        add(ok, "manifest", detail)
        wanted = f"{digest}  docs/source/ALEX_DISPROOF_LEXICON.txt"
        add(wanted in man.read_text().splitlines(), "lexicon-manifest", wanted)
        st, detail = verify_ots(man, ROOT / "stamps/MANIFEST.sha256.ots")
        add(st if st != "verified" else True, "ots", detail)
        st, detail = verify_tsr(man, ROOT / "stamps/MANIFEST.sha256.tsr")
        add(st if st != "verified" else True, "rfc3161", detail)
    else:
        add("pending", "manifest", "not written yet")
        add("pending", "ots", "no stamp")
        add("pending", "rfc3161", "no stamp")
    swh = swhid_record()
    add(swh.get("status", "pending"), "swhid", swh.get("note", swh.get("status", ""))[:180])
    failed = [r for r in rows if r[0] == "failed"]
    for status, name, detail in rows:
        print(_line(status, name, detail))
    print(f"HumanLean {__version__}: {len(rows) - len(failed)} links not failed, {len(failed)} failed")
    return 1 if failed else 0


def cmd_blueprint() -> int:
    from .graph import graph_document
    doc = graph_document()
    colors = {
        "proved": "green",
        "conditional": "orange",
        "computed": "blue",
        "conjectured": "black",
        "challenged": "purple",
        "retracted": "red",
    }
    lines = [
        "% HumanLean argument graph. Not a leanblueprint project.",
        "\\section{Argument graph}",
        "\\begin{itemize}",
    ]
    for node in doc["nodes"]:
        honesty = node.get("honesty", node["kind"])
        lines.append(f"\\item \\textbf{{{node['id']}}} ({honesty}).")
    lines.append("\\end{itemize}")
    lines.append("\\section{Staircase}")
    lines.append("Computed rows agree with Lean anchors or the verifier fails. Computed is not a second proof.")
    lines.append("\\begin{itemize}")
    for row in doc["staircase"]:
        lines.append(
            f"\\item $B=2^{{{(row['B']).bit_length()-1}}}$: odd steps $\\ge {row['odd_steps']}$, "
            f"period $\\ge {row['period']}$ ({row['lean_honesty']})."
        )
    lines.append("\\end{itemize}")
    path = ROOT / "docs/blueprint.tex"
    path.write_text("\n".join(lines) + "\n")
    (ROOT / "graph").mkdir(exist_ok=True)
    (ROOT / "graph/argument_graph.json").write_text(json.dumps(doc, indent=2) + "\n")
    print(f"wrote {path} and graph/argument_graph.json")
    print("colors:", colors)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="humanlean")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("verify")
    p.add_argument("--skip-lake", action="store_true")
    p = sub.add_parser("falsify")
    p.add_argument("claim", nargs="?")
    sub.add_parser("check-banned")
    sub.add_parser("replay")
    p = sub.add_parser("blast")
    p.add_argument("node")
    sub.add_parser("manifest")
    sub.add_parser("stamp")
    sub.add_parser("taxonomy")
    sub.add_parser("fermat-note")
    sub.add_parser("blueprint")
    p = sub.add_parser("watch")
    p.add_argument("--init", action="store_true")
    sub.add_parser("swh-save")
    p = sub.add_parser("release")
    p.add_argument("claim")
    p.add_argument("--doi", default=None)
    p.add_argument("--offline", action="store_true")
    sub.add_parser("citations")
    sub.add_parser("pipeline-doc")
    sub.add_parser("ci-release")
    p = sub.add_parser("audit")
    p.add_argument("target", nargs="?", default="all", choices=["all", "lts", "self"])
    p.add_argument("--lts-repo", default=None)
    p.add_argument("--self-repo", default=None)
    p.add_argument("--verdicts", default=None)
    p.add_argument("--offline", action="store_true")
    sub.add_parser("kernel-replay")
    p = sub.add_parser("kernel-overfull")
    p.add_argument("--extended", action="store_true")
    p = sub.add_parser("claim-map")
    p.add_argument("--repo", required=True)
    p.add_argument("--history", default=None)
    p.add_argument("--out", required=True)
    p = sub.add_parser("audit-faddat")
    p.add_argument("action", choices=["scan", "typecheck", "report"])
    p.add_argument("--repo", required=True)
    p.add_argument("--targets", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--workers", type=int, default=2)
    p = sub.add_parser("typecheck-lts")
    p.add_argument("--map", required=True)
    p.add_argument("--repo", required=True)
    p.add_argument("--history", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--sample", type=int, default=40)
    p = sub.add_parser("lts-precheck")
    p.add_argument("file")
    p.add_argument("problem_id")
    p.add_argument("--lts-repo", default=None)
    p.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    if args.cmd == "verify":
        return cmd_verify(run_lake=not args.skip_lake)
    if args.cmd == "falsify":
        return cmd_falsify(args.claim)
    if args.cmd == "check-banned":
        ok, detail = check_banned()
        print(detail)
        return 0 if ok else 1
    if args.cmd == "replay":
        for row in compare_to_lean():
            print(row["B"], "agree" if row["agree"] else "DISAGREE", row["got_odd_steps"], row["got_period"])
        return 0 if all(r["agree"] for r in compare_to_lean()) else 1
    if args.cmd == "blast":
        print("\n".join(affected_claims({args.node})))
        return 0
    if args.cmd == "manifest":
        # Manifest must not hash itself: write_manifest hashes current files,
        # excluding MANIFEST.sha256. Writing it twice is stable.
        write_manifest()
        write_manifest()
        ok, detail = check_manifest()
        print(detail)
        return 0 if ok else 1
    if args.cmd == "stamp":
        print(json.dumps(stamp(), indent=2))
        return 0
    if args.cmd == "taxonomy":
        print(json.dumps({k: v if k != "open" else {c: len(xs) for c, xs in v.items()} for k, v in emit(ROOT).items()}, indent=2))
        return 0
    if args.cmd == "fermat-note":
        return cmd_fermat()
    if args.cmd == "blueprint":
        return cmd_blueprint()
    if args.cmd == "watch":
        from .watch import run
        code, detail = run(init=args.init)
        print(detail)
        return code
    if args.cmd == "swh-save":
        print(json.dumps(request_swh_save(), indent=2)[:2000])
        return 0
    if args.cmd == "release":
        from .publish import DOI_PENDING
        from .release import release
        doi = args.doi or DOI_PENDING
        report = release(args.claim, doi=doi, network=not args.offline)
        print(json.dumps({k: report[k] for k in ("claim", "doi", "bundle_sha256", "ipfs_cid_v1", "pdf", "stamps_of_bundle", "swh_save", "wayback", "github_release")}, indent=2, default=str)[:4000])
        return 0 if report.get("pdf", {}).get("status") != "failed" else 1
    if args.cmd == "citations":
        from .publish import citation_search
        print(json.dumps(citation_search(), indent=2)[:4000])
        return 0
    if args.cmd == "pipeline-doc":
        from .release import write_static_pipeline_doc
        write_static_pipeline_doc()
        print("wrote docs/PUBLISHING_PIPELINE.md")
        return 0
    if args.cmd == "ci-release":
        from .release import ci_release
        print(json.dumps(ci_release(), indent=2, default=str)[:4000])
        return 0
    if args.cmd == "audit":
        from .audit import run
        out = run(
            target=args.target,
            lts_repo=Path(args.lts_repo) if args.lts_repo else None,
            self_repo=Path(args.self_repo) if args.self_repo else None,
            verdicts=Path(args.verdicts) if args.verdicts else None,
            network=not args.offline,
        )
        print(out)
        return 0
    if args.cmd == "claim-map":
        from .claimmap import write_map
        stats = write_map(Path(args.repo), Path(args.out), Path(args.history) if args.history else None)
        print(json.dumps(stats, indent=2)[:2000])
        return 0
    if args.cmd == "audit-faddat":
        from .faddat_audit import (
            HEAD_PIN,
            build_queue,
            load_results,
            load_targets,
            run_checks,
            scan_corpus,
            throughput,
            write_findings,
            write_report,
        )

        out = Path(args.out)
        out.mkdir(parents=True, exist_ok=True)
        rows = load_targets(Path(args.targets))
        if args.action == "scan":
            scanned = scan_corpus(Path(args.repo), rows)
            queue = build_queue(rows, scanned)
            (out / "static.json").write_text(json.dumps(scanned, indent=2) + "\n")
            (out / "queue.json").write_text(json.dumps(queue) + "\n")
            (out / "pace.json").write_text(json.dumps(throughput(rows)) + "\n")
            from collections import Counter

            tags = Counter(tag for record in scanned for tag in record.get("tags") or [])
            print(json.dumps({"files": len(scanned), "queue": len(queue), "tags": tags.most_common(30), "head": HEAD_PIN}, indent=2))
            return 0
        if args.action == "typecheck":
            queue = json.loads((out / "queue.json").read_text())
            stats = run_checks(queue, Path(args.repo), out / "typecheck.jsonl", workers=args.workers)
            print(json.dumps(stats))
            return 0
        scanned = json.loads((out / "static.json").read_text())
        queue = json.loads((out / "queue.json").read_text())
        pace = json.loads((out / "pace.json").read_text())
        checks = load_results(out / "typecheck.jsonl") if (out / "typecheck.jsonl").exists() else {}
        fidelity = {}
        fid_path = out / "fidelity.json"
        if fid_path.exists():
            for item in json.loads(fid_path.read_text()):
                fidelity[item["problem_id"]] = item
        notes = []
        notes_path = out / "notes.json"
        if notes_path.exists():
            notes = json.loads(notes_path.read_text())
        findings = write_findings(scanned, checks, fidelity, out / "findings.csv")
        write_report(findings, scanned, pace, queue, checks, out / "report.md", notes)
        print(out / "findings.csv")
        return 0
    if args.cmd == "typecheck-lts":
        from .typecheck_lts import run_typecheck
        stats = run_typecheck(
            Path(args.map),
            Path(args.repo),
            Path(args.history),
            Path(args.out),
            workers=args.workers,
            sample=args.sample,
        )
        print(json.dumps(stats, indent=2))
        return 0
    if args.cmd == "lts-precheck":
        from .lts_precheck import cmd as lts_precheck
        argv = [args.file, args.problem_id]
        if args.lts_repo:
            argv.extend(["--lts-repo", args.lts_repo])
        if args.json:
            argv.append("--json")
        return lts_precheck(argv)
    if args.cmd == "kernel-replay":
        from .kernels import replay_report
        from .util import write_json
        report = replay_report()
        write_json(ROOT / "provenance" / "kernel-replay.json", report)
        print(json.dumps(report, indent=2)[:2000])
        return 0 if report["status"] == "verified" else 1
    if args.cmd == "kernel-overfull":
        from .overfull import overfull_report
        from .util import write_json
        report = overfull_report(extended=args.extended)
        if report["status"] != "skipped":
            write_json(ROOT / "provenance" / "overfull.json", report)
        print(json.dumps(report, indent=2)[:3000])
        return 1 if report["status"] == "failed" else 0
    return 2


if __name__ == "__main__":
    sys.exit(main())

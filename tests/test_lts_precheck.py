"""Tests for python3 -m humanlean lts-precheck."""

from __future__ import annotations

import json
import stat
import tempfile
import unittest
from pathlib import Path

from humanlean.cli import main as cli_main
from humanlean.lts_precheck import (
    check_axioms,
    check_axioms_from_log,
    check_banned,
    check_dedupe,
    check_fidelity,
    official_record,
    parse_axiom_report,
    run,
    vacuous_flags,
)

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests" / "fixtures" / "lts_precheck"


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


def make_lts_repo(root: Path) -> Path:
    """A tiny stand-in for lefttosolve2/open-math-agents, used only by these tests."""
    _write(
        root / "data" / "catalog.json",
        json.dumps(
            {
                "meta": {
                    "upstream": "https://github.com/google-deepmind/formal-conjectures",
                    "upstreamCommit": "9097e2f90e66d2f6244209cb1c07f7120d17ec53",
                },
                "problems": [
                    {
                        "id": "Demo.catalog_item",
                        "decl": "Demo.catalog_item",
                        "module": "FormalConjectures.Demo",
                        "kind": "open",
                        "lean": "theorem catalog_item : True",
                    }
                ],
            }
        )
        + "\n",
    )
    _write(
        root / "data" / "extra.json",
        json.dumps(
            {
                "problems": [
                    {"id": "demo-item"},
                    {"id": "vacuous-item"},
                    {"id": "empty-item"},
                ]
            }
        )
        + "\n",
    )
    _write(
        root / "statements" / "demo-item.lean",
        "import Mathlib\n\n"
        "namespace OMA.S_demo_item\n\n"
        "theorem main : True := by sorry\n\n"
        "end OMA.S_demo_item\n",
    )
    _write(
        root / "statements" / "vacuous-item.lean",
        "import Mathlib\n\n"
        "namespace OMA.S_vacuous_item\n\n"
        "theorem main : False → True := by sorry\n\n"
        "end OMA.S_vacuous_item\n",
    )
    _write(
        root / "statements" / "empty-item.lean",
        "import Mathlib\n\n"
        "namespace OMA.S_empty_item\n\n"
        "theorem main : ∀ x : Empty, True := by sorry\n\n"
        "end OMA.S_empty_item\n",
    )
    _write(
        root / "reductions" / "Demo.split.R1.lean",
        "import FormalConjectures.Demo\n\n"
        "namespace OMA.R_Demo_split_R1\n\n"
        "def H1 : Prop := True\n\n"
        "def H2 : Prop := True\n\n"
        "theorem main : H1 → H2 → type_of% @Demo.catalog_item := by\n"
        "  intro h1 h2\n"
        "  exact h1\n\n"
        "end OMA.R_Demo_split_R1\n",
    )
    check = root / "tools" / "check.sh"
    _write(
        check,
        "#!/usr/bin/env bash\n"
        "set -euo pipefail\n"
        "FILE=\"$1\"\n"
        "OUT=\"$2\"\n"
        "if grep -q FAIL_LTS_CHECK \"$FILE\"; then\n"
        "  printf '%s\\n' '{\"verdict\":\"rejected\",\"reason\":\"stub rejected\",\"log\":\"\"}' > \"$OUT\"\n"
        "  exit 1\n"
        "fi\n"
        "printf '%s\\n' \"{\\\"verdict\\\":\\\"accepted\\\",\\\"reason\\\":\\\"\\\",\\\"log\\\":\\\"'OMA.solution' does not depend on any axioms\\\"}\" > \"$OUT\"\n"
        "exit 0\n",
    )
    check.chmod(check.stat().st_mode | stat.S_IEXEC)
    _write(root / "tools" / "lint.py", "# stub\n")
    _write(root / "proofs" / ".keep", "")
    # A git repo so git show of main works; tests also read the worktree as fallback.
    import subprocess

    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    subprocess.run(["git", "add", "-A"], cwd=root, check=True)
    subprocess.run(
        ["git", "-c", "user.email=test@example.com", "-c", "user.name=test", "commit", "-q", "-m", "init"],
        cwd=root,
        check=True,
    )
    subprocess.run(["git", "branch", "-M", "main"], cwd=root, check=True)
    return root


def quiet_gh(_args):
    return 0, [], ""


def status_of(report: dict, name: str) -> str:
    for row in report["checks"]:
        if row["name"] == name:
            return row["status"]
    raise KeyError(name)


def detail_of(report: dict, name: str) -> str:
    for row in report["checks"]:
        if row["name"] == name:
            return row.get("detail") or ""
    raise KeyError(name)


class VacuityTests(unittest.TestCase):
    def test_false_hypothesis(self):
        flags = vacuous_flags("False → True")
        self.assertTrue(any("False" in f for f in flags), flags)

    def test_empty_binder(self):
        flags = vacuous_flags("∀ x : Empty, True")
        self.assertTrue(any("empty" in f.lower() for f in flags), flags)

    def test_contradictory_instances(self):
        flags = vacuous_flags("[IsEmpty α] [Nonempty α] → True")
        self.assertTrue(any("contradictory" in f for f in flags), flags)

    def test_ordinary_statement_is_clean(self):
        self.assertEqual(vacuous_flags("type_of% @OMA.S_demo_item.main"), [])


class BannedTests(unittest.TestCase):
    def test_sorry_is_caught(self):
        row = check_banned((FIX / "fail_banned.lean").read_text())
        self.assertEqual(row["status"], "FAIL")
        self.assertTrue(any(h["rule"] == "sorry" for h in row["hits"]))

    def test_comments_and_strings_do_not_trigger(self):
        row = check_banned((FIX / "pass_comments_and_strings.lean").read_text())
        self.assertEqual(row["status"], "PASS", row)

    def test_print_axioms_is_not_an_axiom_declaration(self):
        row = check_banned("theorem OMA.solution : True := trivial\n#print axioms OMA.solution\n")
        self.assertEqual(row["status"], "PASS", row)

    def test_axiom_declaration(self):
        row = check_banned((FIX / "fail_axiom_decl.lean").read_text())
        self.assertEqual(row["status"], "FAIL")
        self.assertTrue(any(h["rule"] == "axiom" for h in row["hits"]))

    def test_autoimplicit(self):
        row = check_banned((FIX / "fail_autoimplicit.lean").read_text())
        self.assertEqual(row["status"], "FAIL")
        self.assertTrue(any(h["rule"] == "autoImplicit" for h in row["hits"]))

    def test_autoimplicit_false_is_allowed(self):
        row = check_banned(
            "set_option autoImplicit false\n\ntheorem OMA.solution : True := trivial\n"
        )
        self.assertEqual(row["status"], "PASS", row)


class AxiomParseTests(unittest.TestCase):
    def test_whitelist(self):
        log = "'OMA.solution' depends on axioms: [propext, Classical.choice, Quot.sound]"
        row = check_axioms_from_log(log, "OMA.solution")
        self.assertEqual(row["status"], "PASS")
        self.assertEqual(row["axioms"], ["propext", "Classical.choice", "Quot.sound"])

    def test_ofreducebool_fails(self):
        log = "'OMA.solution' depends on axioms: [Lean.ofReduceBool]"
        row = check_axioms_from_log(log, "OMA.solution")
        self.assertEqual(row["status"], "FAIL")
        self.assertIn("Lean.ofReduceBool", row["detail"])

    def test_none(self):
        log = "'OMA.solution' does not depend on any axioms"
        row = check_axioms_from_log(log, "OMA.solution")
        self.assertEqual(row["status"], "PASS")
        self.assertEqual(row["axioms"], [])

    def test_parse_several(self):
        log = (
            "'Foo' depends on axioms: [propext]\n"
            "'OMA.solution' depends on axioms: [Classical.choice]\n"
        )
        found = parse_axiom_report(log, "OMA.solution")
        self.assertEqual(list(found.values())[0], ["Classical.choice"])


class PrecheckIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="hl-lts-fx-")
        self.repo = make_lts_repo(Path(self.tmp.name) / "open-math-agents")

    def tearDown(self):
        self.tmp.cleanup()

    def precheck(self, fixture: str, problem_id: str = "demo-item", **kwargs):
        kw = {"run_check_sh": False, "gh_list": quiet_gh}
        kw.update(kwargs)
        return run(FIX / fixture, problem_id, self.repo, **kw)

    def test_passing_fixture(self):
        report = self.precheck("pass_solution.lean")
        self.assertEqual(status_of(report, "statement_fidelity"), "PASS", report)
        self.assertEqual(status_of(report, "banned_tokens"), "PASS", report)
        self.assertTrue(report["ok"])

    def test_whitespace_and_comments_still_match(self):
        report = self.precheck("pass_whitespace.lean")
        self.assertEqual(status_of(report, "statement_fidelity"), "PASS", report)

    def test_fail_fidelity_prints_diff(self):
        report = self.precheck("fail_fidelity.lean")
        self.assertEqual(status_of(report, "statement_fidelity"), "FAIL")
        row = next(c for c in report["checks"] if c["name"] == "statement_fidelity")
        self.assertTrue(row.get("diff"))
        self.assertIn("OMA.S_demo_item.main", row["diff"])
        self.assertIn("OMA.S_demo_item.other", row["diff"])
        self.assertFalse(report["ok"])

    def test_fail_banned(self):
        report = self.precheck("fail_banned.lean")
        self.assertEqual(status_of(report, "banned_tokens"), "FAIL")

    def test_fail_vacuous(self):
        report = self.precheck("fail_vacuous.lean", "vacuous-item")
        self.assertEqual(status_of(report, "statement_fidelity"), "FAIL")
        self.assertIn("vacuous", detail_of(report, "statement_fidelity").lower())

    def test_fail_empty_domain(self):
        report = self.precheck("fail_empty_domain.lean", "empty-item")
        self.assertEqual(status_of(report, "statement_fidelity"), "FAIL")
        row = next(c for c in report["checks"] if c["name"] == "statement_fidelity")
        self.assertTrue(row["vacuous"])

    def test_catalog_target(self):
        src = "import FormalConjectures.Demo\n\ntheorem OMA.solution : type_of% @Demo.catalog_item := by\n  trivial\n"
        path = Path(self.tmp.name) / "cat.lean"
        path.write_text(src)
        report = run(path, "Demo.catalog_item", self.repo, run_check_sh=False, gh_list=quiet_gh)
        self.assertEqual(status_of(report, "statement_fidelity"), "PASS", report)

    def test_reduction_step(self):
        src = (
            "import OMAReductions.R_Demo_split_R1\n\n"
            "theorem OMA.solution : OMA.R_Demo_split_R1.H1 := by\n"
            "  trivial\n"
        )
        path = Path(self.tmp.name) / "step.lean"
        path.write_text(src)
        report = run(path, "Demo.split.R1.H1", self.repo, run_check_sh=False, gh_list=quiet_gh)
        self.assertEqual(status_of(report, "statement_fidelity"), "PASS", report)

    def test_check_sh_pass_and_fail(self):
        good = self.precheck("pass_solution.lean", run_check_sh=True)
        self.assertEqual(status_of(good, "lts_check.sh"), "PASS", good)
        bad = self.precheck("fail_checksh.lean", run_check_sh=True)
        self.assertEqual(status_of(bad, "lts_check.sh"), "FAIL", bad)

    def test_check_sh_skipped_without_repo(self):
        # Path() of a missing repo is still "explicit"; pass None via run() by
        # not discovering: we override by calling the check through run() with
        # a non-existent explicit repo? Use lts_repo=None and an empty discover
        # is not injectable. Direct check is enough: no clone argument plus
        # run_check_sh on a call that sets lts_repo to a dummy without check.sh.
        dummy = Path(self.tmp.name) / "not-lts"
        dummy.mkdir()
        report = run(FIX / "pass_solution.lean", "demo-item", dummy, run_check_sh=True, gh_list=quiet_gh)
        self.assertEqual(status_of(report, "lts_check.sh"), "SKIP")
        self.assertIn("was not run", detail_of(report, "lts_check.sh").lower())

    def test_dedupe_fail_and_pass(self):
        def hits(args):
            if args[0] == "issue":
                return 0, [{"number": 1, "title": "Review: demo-item", "url": "https://example/1", "author": {"login": "other"}}], ""
            return 0, [], ""

        report = self.precheck("pass_solution.lean", gh_list=hits)
        self.assertEqual(status_of(report, "dedupe"), "FAIL")
        clean = self.precheck("pass_solution.lean", gh_list=quiet_gh)
        self.assertEqual(status_of(clean, "dedupe"), "PASS")

    def test_cli_json_and_exit_codes(self):
        import io
        from contextlib import redirect_stdout

        buf = io.StringIO()
        with redirect_stdout(buf):
            code = cli_main(
                [
                    "lts-precheck",
                    str(FIX / "pass_solution.lean"),
                    "demo-item",
                    "--lts-repo",
                    str(self.repo),
                    "--json",
                ]
            )
        payload = json.loads(buf.getvalue())
        self.assertEqual(payload["problem_id"], "demo-item")
        self.assertIn(code, (0, 1, 2))
        report = self.precheck("pass_solution.lean", run_check_sh=True)
        self.assertTrue(report["ok"], report)
        report_bad = self.precheck("fail_fidelity.lean", run_check_sh=True)
        self.assertFalse(report_bad["ok"])

    def test_missing_file_exits_nonzero(self):
        missing = Path(self.tmp.name) / "nope.lean"
        report = run(missing, "demo-item", self.repo, run_check_sh=False, gh_list=quiet_gh)
        self.assertFalse(report["ok"])
        self.assertIn("not found", report.get("error") or "")


class LiveAxiomTests(unittest.TestCase):
    """Compile tiny self-contained files when `lean` is on PATH."""

    def test_true_has_no_disallowed_axioms(self):
        row = check_axioms(FIX / "pass_axioms.lean", (FIX / "pass_axioms.lean").read_text())
        if row["status"] == "SKIP":
            self.skipTest(row["detail"])
        self.assertEqual(row["status"], "PASS", row)
        self.assertEqual(axioms_illegal_safe(row["axioms"]), [])

    def test_extra_axiom_is_rejected(self):
        row = check_axioms(FIX / "fail_axioms.lean", (FIX / "fail_axioms.lean").read_text())
        if row["status"] == "SKIP":
            self.skipTest(row["detail"])
        self.assertEqual(row["status"], "FAIL", row)
        self.assertIn("HiddenAx", row["detail"])


def axioms_illegal_safe(axioms):
    from humanlean.lts_precheck import axioms_illegal

    return axioms_illegal(axioms)


class OfficialRecordTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="hl-lts-off-")
        self.repo = make_lts_repo(Path(self.tmp.name) / "open-math-agents")

    def tearDown(self):
        self.tmp.cleanup()

    def test_statement_and_catalog(self):
        rec = official_record("demo-item", [self.repo])
        self.assertEqual(rec["kind"], "statement")
        self.assertEqual(rec["expected_type"], "type_of% @OMA.S_demo_item.main")
        rec = official_record("Demo.catalog_item", [self.repo])
        self.assertEqual(rec["kind"], "catalog")
        rec = official_record("missing-id", [self.repo])
        self.assertEqual(rec["kind"], "missing")


if __name__ == "__main__":
    unittest.main()

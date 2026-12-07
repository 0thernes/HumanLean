"""Per-claim application of attacks/taxonomy.json.

Statuses are survived, not_applicable, or open. Survived is not a guarantee.
Open items are listed because a hostile reading still has somewhere to press.
"""

from __future__ import annotations

S = "survived"
NA = "not_applicable"
O = "open"


def _s(evidence: str, check: str) -> dict:
    return {"status": S, "evidence": evidence, "check": check}


def _na(reason: str) -> dict:
    return {"status": NA, "reason": reason}


def _o(note: str) -> dict:
    return {"status": O, "note": note}


def _common_checker() -> dict:
    """Checker-trust items shared by every Lean claim in this repo."""
    return {
        "kernel_bug": _o(
            "Pinned to leanprover/lean4:v4.35.0, which is after the v4.32.2 fix for "
            "lean4#14576 (PR #14577, commit a39eab69). Nightlies before 2026-07-29 are "
            "refused even if their version number is higher. No second kernel "
            "(lean4checker, nanoda, lean4lean) was run in this environment, so a "
            "single-kernel acceptance is not an independent replay."
        ),
        "native_decide_extern": _s(
            "Comment-stripped scan rejects sorry outside Challenge files, and rejects "
            "native_decide, implemented_by, and extern.",
            "python3 -m humanlean check-banned",
        ),
        "custom_axioms": _s(
            "VerifyAxioms.lean locks #print axioms with #guard_msgs. The permitted set "
            "is only propext, Classical.choice, and Quot.sound.",
            "lake build VerifyAxioms",
        ),
        "toolchain_tampering": _o(
            "lean-toolchain is hashed in MANIFEST.sha256 and must read "
            "leanprover/lean4:v4.35.0. The compiler binary itself is not pinned by a "
            "published tarball hash in this certificate, so a replaced `lean` on the "
            "PATH would not be caught by the manifest."
        ),
        "certificate_tampering": _s(
            "The verifier recomputes SHA-256 of every manifest path and rejects a "
            "one-byte edit. Comparator rejects a statement whose text drifted.",
            "python3 -m humanlean verify",
        ),
        "stamp_forgery": _o(
            "OpenTimestamps and RFC 3161 tooling is implemented and checks a digest "
            "mismatch. A stamp is survived only after a live verifier result says "
            "verified. Until then this class stays open rather than being called sealed."
        ),
        "axiom_inconsistency": _o(
            "The axiom audit lists the axioms. It does not prove that Lean's kernel "
            "plus propext, Classical.choice, and Quot.sound is consistent."
        ),
    }


def _no_external_source() -> dict:
    return {
        "misquoted_theorem": _na("This claim cites no external theorem."),
        "erratum": _na("This claim cites no external source that could carry an erratum."),
        "corrigendum": _na("This claim cites no external source that could carry a corrigendum."),
        "addendum": _na("This claim cites no external source that could carry an addendum."),
        "expression_of_concern": _na("This claim cites no external source."),
        "retraction": _na("This claim cites no external source."),
        "arxiv_version": _na("This claim cites no arXiv identifier."),
        "agent_asserted_source": _na("This claim does not rely on an agent-asserted source."),
    }


def _not_statistical() -> dict:
    return {
        "type_i_error": _na("Not a statistical hypothesis test."),
        "type_ii_error": _na("Not a statistical hypothesis test."),
        "anomaly": _na("Not a statistical or experimental claim."),
    }


def arith() -> dict:
    c = {
        "counterexample": _s(
            "A search of n = 0..5000 finds no n with n + n ≠ 2 * n. The universal "
            "statement is the kernel-checked theorem HumanLean.Arithmetic.double_add.",
            "python3 -m humanlean falsify arith-double",
        ),
        "minimal_counterexample": _s(
            "The same finite search would return the least counterexample if one "
            "existed below 5000, and the Lean proof covers every n.",
            "python3 -m humanlean falsify arith-double",
        ),
        "witness_to_negation": _s(
            "The perturbed statement ∀ n, n + n = 3 * n is refuted by the witness n = 1.",
            "HumanLean.Adversarial.not_double_eq_triple",
        ),
        "proof_of_negation": _s(
            "not_double_eq_triple is a kernel-checked term of "
            "(∀ n, n + n = 3 * n) → False. No term of (∀ n, n + n = 2 * n) → False "
            "is accepted; the positive theorem is checked.",
            "HumanLean.Adversarial.not_double_eq_triple",
        ),
        "reductio": _na("The proof is omega's arithmetic certificate, not a prose reductio."),
        "contrapositive": _na("The statement is an equation, not a contrapositive reformulation."),
        "countermodel": _na("No claim is made about nonstandard models of arithmetic."),
        "nonconstructive_disproof": _na("The claim is not a disproof."),
        "falsifying_assignment": _s(
            "2 + 2 = 5 is rejected by decide +kernel.",
            "HumanLean.Adversarial.not_two_plus_two_eq_five",
        ),
        "farkas": _na("No real-linear system is claimed."),
        "obstruction_invariant": _na("No auxiliary invariant is used."),
        "edge_degenerate": _s(
            "n = 0 is included: 0 + 0 = 2 * 0, and it is in the falsify range.",
            "python3 -m humanlean falsify arith-double",
        ),
        "pathological": _na("No nearby dynamical system is in the statement."),
        "blowup_singularity": _na("No division and no limit."),
        "non_sequitur": _s(
            "lake build elaborates PalomarSolution.double_add through the kernel.",
            "lake build",
        ),
        "circular_reasoning": _s(
            "The proof term is omega, not an assumption of double_add.",
            "HumanLean.Arithmetic.double_add",
        ),
        "vacuous_truth": _s(
            "There is no hypothesis. nv_double exhibits n = 2.",
            "HumanLean.NonVacuity.nv_double",
        ),
        "fallacy": _s(
            "The English sentence is the equation that appears in the theorem.",
            "claims/arith-double/STATEMENT_FIDELITY.md",
        ),
        "broken_lemma": _s(
            "The proof depends only on Lean core arithmetic, which the build checks.",
            "lake build",
        ),
        "statement_fidelity": _s(
            "Formal statement: ∀ n : Nat, n + n = 2 * n, and the corollary 2 + 2 = 4.",
            "claims/arith-double/STATEMENT_FIDELITY.md",
        ),
        "hidden_hypothesis": _na("The statement has no hypotheses."),
        "independence": _na("No unprovability result is asserted."),
        "barrier": _na("This is not offered as progress on an open problem."),
        "conditional_on_conjecture": _na("The theorem is closed."),
        "numeric_certificate": _s(
            "2 + 2 = 4 is decide +kernel, and the Python search agrees.",
            "HumanLean.Arithmetic.two_plus_two",
        ),
        "overflow_off_by_one": _s(
            "Lean Nat and Python int are unbounded. The search includes both endpoints.",
            "python3 -m humanlean falsify arith-double",
        ),
        "replay_disagreement": _s(
            "Python recomputes n + n == 2 * n for n = 0..5000.",
            "python3 -m humanlean falsify arith-double",
        ),
        "search_range_gap": _na("The Lean proof is universal. The finite search is only a sanity filter."),
        "falsification_test": _s(
            "A falsifier is a natural n with n + n ≠ 2 * n. The command searches and exits nonzero if it finds one.",
            "python3 -m humanlean falsify arith-double",
        ),
    }
    c.update(_common_checker())
    c.update(_no_external_source())
    c.update(_not_statistical())
    return c


def comb() -> dict:
    c = {
        "counterexample": _s(
            "decide +kernel checks all triples in Fin 2. A non-colliding triple would fail the build.",
            "HumanLean.Combinatorial.pigeon",
        ),
        "minimal_counterexample": _s(
            "The domain is finite and fully decided, so a least counterexample cannot hide.",
            "HumanLean.Combinatorial.pigeon",
        ),
        "witness_to_negation": _s(
            "not_swapped_pigeon exhibits two distinct values in Fin 2, the swapped claim.",
            "HumanLean.Adversarial.not_swapped_pigeon",
        ),
        "proof_of_negation": _s(
            "not_pigeon_conjunction is a term of the negation of the conjunctive strengthening.",
            "HumanLean.Adversarial.not_pigeon_conjunction",
        ),
        "reductio": _na("The finite fact is decided, not argued by contradiction in prose."),
        "contrapositive": _na("No contrapositive reformulation is used."),
        "countermodel": _na("The claim is about the concrete type Fin, not an axiomatic geometry."),
        "nonconstructive_disproof": _na("The claim is not a disproof. pigeon_fun hands the colliding indices."),
        "falsifying_assignment": _s(
            "Replacing the disjunction by a conjunction is decided false.",
            "HumanLean.Adversarial.not_pigeon_conjunction",
        ),
        "farkas": _na("No real-linear feasibility system."),
        "obstruction_invariant": _na("No invariant beyond the finite disjunction."),
        "edge_degenerate": _s(
            "The constant function Fin 3 → Fin 2 is a collision, so the empty-looking case is inhabited.",
            "HumanLean.NonVacuity.nv_pigeon",
        ),
        "pathological": _na("No continuous or infinite family is quantified."),
        "blowup_singularity": _na("No division."),
        "non_sequitur": _s("lake build checks pigeon and pigeon_fun.", "lake build"),
        "circular_reasoning": _s(
            "pigeon is decided from Fin equality. pigeon_fun only unpacks that disjunction.",
            "HumanLean.Combinatorial.pigeon_fun",
        ),
        "vacuous_truth": _s(
            "nv_pigeon applies the theorem to the constant-zero function.",
            "HumanLean.NonVacuity.nv_pigeon",
        ),
        "fallacy": _s(
            "The English pigeonhole sentence is matched to the Fin encoding in the fidelity note. "
            "The encoding is not a silent swap of Fin 3 and Fin 2.",
            "claims/comb-pigeon/STATEMENT_FIDELITY.md",
        ),
        "broken_lemma": _s("No lemma outside this development.", "lake build"),
        "statement_fidelity": _s(
            "Any f : Fin 3 → Fin 2 collides. The decided core is three values in Fin 2.",
            "claims/comb-pigeon/STATEMENT_FIDELITY.md",
        ),
        "hidden_hypothesis": _na("No hypothesis."),
        "independence": _na("No unprovability claim."),
        "barrier": _na("Not offered as an attack on an open problem."),
        "conditional_on_conjecture": _na("Closed finite statement."),
        "numeric_certificate": _s(
            "The decided Boolean is the certificate. There is no separate mantissa.",
            "HumanLean.Combinatorial.pigeon",
        ),
        "overflow_off_by_one": _s(
            "Fin 3 and Fin 2 are the stated sizes. The swapped theorem uses Fin 2 into a non-collision.",
            "HumanLean.Adversarial.not_swapped_pigeon",
        ),
        "replay_disagreement": _s(
            "Python enumerates all 8 triples and checks the disjunction.",
            "python3 -m humanlean falsify comb-pigeon",
        ),
        "search_range_gap": _s(
            "Both the kernel decision and the Python enumeration cover every triple in Fin 2.",
            "python3 -m humanlean falsify comb-pigeon",
        ),
        "falsification_test": _s(
            "A falsifier is a triple of Fin 2 values with a ≠ b, a ≠ c, and b ≠ c.",
            "python3 -m humanlean falsify comb-pigeon",
        ),
    }
    c.update(_common_checker())
    c.update(_no_external_source())
    c.update(_not_statistical())
    return c


def cond() -> dict:
    c = {
        "counterexample": _s(
            "A counterexample of the conditional statement would be an ok with Checked 8 ok "
            "and ok 8 = false. at_bound is that implication, kernel-checked.",
            "HumanLean.Conditional.at_bound",
        ),
        "minimal_counterexample": _na("The bound 8 is a parameter in one implication, not a search over minimal counterexamples."),
        "witness_to_negation": _s(
            "The checker that is always false witnesses the negation of the unconditioned conclusion.",
            "HumanLean.Adversarial.adv_drop_hver",
        ),
        "proof_of_negation": _s(
            "adv_drop_hver is a term of ¬ ∀ ok, ok 8 = true.",
            "HumanLean.Adversarial.adv_drop_hver",
        ),
        "reductio": _na("The proof is universal instantiation, not a reductio."),
        "contrapositive": _na("No contrapositive is used."),
        "countermodel": _s(
            "ok := fun _ => false is a countermodel of the claim with hver dropped.",
            "HumanLean.Adversarial.adv_drop_hver",
        ),
        "nonconstructive_disproof": _na("The claim is not a disproof."),
        "falsifying_assignment": _s(
            "The Boolean assignment ok 8 = false falsifies the conclusion and is rejected once hver is assumed.",
            "HumanLean.Adversarial.adv_drop_hver",
        ),
        "farkas": _na("No real-linear system."),
        "obstruction_invariant": _na("No invariant."),
        "edge_degenerate": _s(
            "n = 8 is the endpoint of n ≤ 8, and Nat.le_refl supplies it. n = 0 is covered by the same hypothesis shape.",
            "HumanLean.Conditional.at_bound",
        ),
        "pathological": _na("ok is an arbitrary Bool-valued function. That is the whole domain."),
        "blowup_singularity": _na("No division."),
        "non_sequitur": _s("The proof is one application of hver.", "HumanLean.Conditional.at_bound"),
        "circular_reasoning": _s(
            "hver is a hypothesis, not a use of at_bound.",
            "HumanLean.Conditional.at_bound",
        ),
        "vacuous_truth": _s(
            "nv_checked shows Checked 8 is satisfiable, by the checker that always returns true.",
            "HumanLean.NonVacuity.nv_checked",
        ),
        "fallacy": _s(
            "The English claim says the result is conditional on hver and does not say every checker accepts 8.",
            "claims/cond-checked/STATEMENT_FIDELITY.md",
        ),
        "broken_lemma": _s("No external lemma.", "lake build"),
        "statement_fidelity": _s(
            "Formal statement: (hver : Checked 8 ok) → ok 8 = true.",
            "claims/cond-checked/STATEMENT_FIDELITY.md",
        ),
        "hidden_hypothesis": _s(
            "Dropping hver makes the conclusion false, so the hypothesis is necessary and it is named.",
            "HumanLean.Adversarial.adv_drop_hver",
        ),
        "independence": _na("No unprovability claim."),
        "barrier": _na("The example is a demonstration of a named hypothesis, not a method aimed at an open conjecture."),
        "conditional_on_conjecture": _s(
            "Honesty label is conditional. The hypothesis is named hver. It is not an open conjecture; it is a parameter.",
            "claims/cond-checked/claim.json",
        ),
        "numeric_certificate": _na("No numeric certificate besides the literal 8."),
        "overflow_off_by_one": _s(
            "The instantiated index is 8, the same bound that appears in Checked 8.",
            "HumanLean.Conditional.at_bound",
        ),
        "replay_disagreement": _s(
            "Python checks that the always-true checker satisfies the hypothesis and the always-false checker refutes the bare conclusion.",
            "python3 -m humanlean falsify cond-checked",
        ),
        "search_range_gap": _na("Not a search."),
        "falsification_test": _s(
            "To refute the conditional claim, give ok with Checked 8 ok and ok 8 = false. "
            "The falsify command checks that no such ok exists in the two extremal checkers, "
            "and that the bare conclusion is false.",
            "python3 -m humanlean falsify cond-checked",
        ),
    }
    c.update(_common_checker())
    c.update(_no_external_source())
    c.update(_not_statistical())
    return c


def collatz() -> dict:
    c = {
        "counterexample": _s(
            "A counterexample of the unconditional theorem is a positive cycle of length d ≥ 1 "
            "on x ∉ {1, 2} with fewer than 971 odd steps or d < 1539. The kernel-checked "
            "theorem says there is none, given the 2^18 element lower bound proved in the "
            "vendored development. The trivial cycle is not a counterexample: it is excluded "
            "by h1 and h2, and adv_cf_trivial_cycle_L1 shows the certificate does not ban it.",
            "FormalAtlas.collatz_nontrivial_cycle_odd_steps_ge_971_cf",
        ),
        "minimal_counterexample": _s(
            "The element lower bound is the lemma collatz_nontrivial_cycle_elements_gt_2pow18, "
            "a dependency of the unconditional theorem, and the build checks it. The cycle "
            "bound is not itself proved by an informal least-counterexample story.",
            "vendor FormalAtlas.collatz_nontrivial_cycle_elements_gt_2pow18",
        ),
        "witness_to_negation": _s(
            "No witness of a short positive nontrivial cycle is produced, and the unconditional "
            "theorem is a proof that none exists under its hypotheses. The trivial cycle is "
            "exhibited and shown not to be excluded.",
            "FormalAtlas.ContFracTests.adv_cf_trivial_cycle_sandwich",
        ),
        "proof_of_negation": _s(
            "Tampered and swapped certificates are terms showing those Boolean statements are false. "
            "There is no accepted term of the negation of the cycle bound.",
            "FormalAtlas.ContFracTests.adv_cf_tampered_mantissa",
        ),
        "reductio": _s(
            "cf_best_upper_approx and cf_cycle_exclusion use Nat.le_of_not_lt. The resulting "
            "terms are kernel-checked. This does not audit the English for a hidden case; "
            "the formal hypotheses are the cases.",
            "FormalAtlas.cf_cycle_exclusion",
        ),
        "contrapositive": _na(
            "The formal statement is the direct lower bound, not a contrapositive substitute for Collatz."
        ),
        "countermodel": _na(
            "The theorem is about Lean's Nat and Int. No claim is made that every model of a weak arithmetic satisfies it."
        ),
        "nonconstructive_disproof": _na(
            "Collatz is not claimed to be disproved. A witness-free disproof of Collatz would be rejected by the red-team checklist."
        ),
        "falsifying_assignment": _s(
            "Flipping one mantissa in the 2^18 certificate makes cfCycleCert return false, by decide +kernel.",
            "FormalAtlas.ContFracTests.adv_cf_tampered_mantissa",
        ),
        "farkas": _na(
            "The obstruction is an integer Farey argument, not a Farkas certificate for a real linear program."
        ),
        "obstruction_invariant": _s(
            "cf_best_upper_approx is the obstruction. nv_cf_best_upper_tight shows equality is attained at (485, 306), so the inequality is sharp rather than slack nonsense.",
            "FormalAtlas.ContFracTests.nv_cf_best_upper_tight",
        ),
        "edge_degenerate": _s(
            "Hypotheses require x > 0, x ≠ 1, x ≠ 2, d ≥ 1. The trivial cycle meets the sandwich at L = 1 and fails the excluding certificate.",
            "FormalAtlas.ContFracTests.adv_cf_trivial_cycle_L1",
        ),
        "pathological": _s(
            "Replacing the base 3 by 5 in the shape  a^306 < 2^485  fails, by decide +kernel. "
            "Negative cycles are outside hx : 0 < x. This does not re-run the whole Collatz argument on 5x+1.",
            "HumanLean.Adversarial.cert_shape_fails_for_five",
        ),
        "blowup_singularity": _na(
            "The formal bound is an inequality of natural numbers. It does not divide by a cycle length or take a real limit."
        ),
        "non_sequitur": _s(
            "lake build of the vendored FormalAtlas, including CollatzContFrac and CollatzContFracTests, succeeded on Lean 4.35.0 without modifying those proofs.",
            "lake build in vendor/collatz-contfrac/atlas-lean",
        ),
        "circular_reasoning": _s(
            "The unconditional theorem does not assume that every orbit reaches 1. "
            "That assumption is the named hypothesis hver and appears only on the conditional theorems.",
            "signature of collatz_nontrivial_cycle_odd_steps_ge_971_cf",
        ),
        "vacuous_truth": _o(
            "The unconditional hypotheses are witnessed tightly by nv_cf_best_upper_tight and nv_cf_window_665. "
            "Satisfiability of hver (every integer from 1 to 2^71 reaches 1) is not proved in Lean. "
            "If hver were false, the conditional bound would be vacuously true. It stays labeled conditional."
        ),
        "fallacy": _s(
            "The claim text says the bound is not a proof of Collatz. The formal conclusion is an inequality on oddCount and d, not ∀ n, ∃ k, T^k(n) = 1.",
            "claims/collatz-cycle-bound/STATEMENT_FIDELITY.md",
        ),
        "broken_lemma": _s(
            "The dependency nodes (the 2^18 element lemma, cf_cycle_bound_of_cert, the Farey certificates) are in the argument graph and in the modules that lake build checked. No erratum is known against them.",
            "graph/argument_graph.json",
        ),
        "statement_fidelity": _s(
            "971 odd steps and period 1539 match the unconditional conclusion. "
            "72057431991 and 114208327604 match the conditional conclusion. hver is named on that theorem only.",
            "claims/collatz-cycle-bound/STATEMENT_FIDELITY.md",
        ),
        "hidden_hypothesis": _s(
            "hver is explicit on the 2^71 theorem and absent from the 971 theorem. "
            "Positivity and exclusion of the trivial cycle are explicit hypotheses, not side conditions.",
            "claims/collatz-cycle-bound/Challenge.lean",
        ),
        "independence": _na("No independence or unprovability theorem is stated."),
        "barrier": _o(
            "The continued-fraction method yields a finite cycle lower bound for each finite verification limit B. "
            "It does not exclude divergent trajectories, and it does not prove Collatz. "
            "There is no formalized barrier theorem in this repo showing the method is incapable; the limitation is a scope label plus the shape of the theorems."
        ),
        "conditional_on_conjecture": _s(
            "The 2^71 bound is conditional on hver, not on the Collatz conjecture. "
            "The 971 bound does not assume Collatz. Neither theorem is labeled proved-unconditionally when it is not.",
            "FormalAtlas.collatz_nontrivial_cycle_odd_steps_ge_of_barina",
        ),
        "numeric_certificate": _s(
            "Python recomputes the Farey window at 2^18, 2^40, 2^60, and 2^71 and matches the Lean numerators, denominators, odd-step bounds, and period bounds. "
            "The 2^18 power inequalities are also checked with exact Python integers.",
            "python3 -m humanlean replay",
        ),
        "overflow_off_by_one": _s(
            "L = 2^18 + 1 = 262145 is the constant in the certificate, and successor_2pow18 checks that arithmetic. "
            "adv_cf_971_sharp_at_2pow18 shows (1539, 971) still meets the sandwich, so the window is tight for this method rather than an off-by-one slip.",
            "HumanLean.Adversarial.successor_2pow18",
        ),
        "replay_disagreement": _s(
            "The second-language replay agrees with the four Lean anchors. Disagreement would fail the verifier.",
            "python3 -m humanlean replay",
        ),
        "search_range_gap": _o(
            "The continued-fraction step excludes a whole window with one inequality, so that step has no per-odd-count search gap. "
            "The unconditional theorem still depends on collatz_nontrivial_cycle_elements_gt_2pow18. "
            "HumanLean did not re-implement that 2^18 descent search in a second language; the Lean build is the check we have."
        ),
        "misquoted_theorem": _s(
            "971 and 72057431991 are attributed to the Lean theorems and the replay, not to a numbered theorem of Eliahou or Barina. "
            "Eliahou 1993 is cited as the method's literature, with no theorem number, because the PDF's theorem numbers were not extracted. "
            "Barina 2025 is cited for the abstract sentence that the verification limit is 2^71, which is what Crossref returned.",
            "claims/collatz-cycle-bound/sources/barina-2025.crossref.json",
        ),
        "erratum": _s(
            "Crossref records for the two cited DOIs were fetched and stored. Their relation and update-to fields were empty at certification.",
            "python3 -m humanlean watch",
        ),
        "corrigendum": _s(
            "Same stored Crossref records: no corrigendum relation.",
            "claims/collatz-cycle-bound/sources/eliahou-1993.crossref.json",
        ),
        "addendum": _s(
            "Same stored Crossref records: no addendum relation.",
            "claims/collatz-cycle-bound/sources/eliahou-1993.crossref.json",
        ),
        "expression_of_concern": _s(
            "Same stored Crossref records: no expression-of-concern relation. Crossref is not a complete list of every editorial notice.",
            "claims/collatz-cycle-bound/sources/barina-2025.crossref.json",
        ),
        "retraction": _s(
            "Same stored Crossref records: no retraction relation.",
            "claims/collatz-cycle-bound/sources/barina-2025.crossref.json",
        ),
        "arxiv_version": _na(
            "The cited mathematical sources are Crossref DOIs, not arXiv identifiers. The arXiv search for Barina and Collatz did not return these two papers."
        ),
        "agent_asserted_source": _o(
            "The abstract of DOI 10.1007/s11227-025-07337-0 says the verification limit is 2^71. "
            "The formal hypothesis hver says every integer n with 1 ≤ n ≤ 2^71 reaches 1 under this development's map T. "
            "The paper's exact definition of the checked set (which n, which map, which endpoint) was not extracted from the full text, so that identification stays open and agent-limited."
        ),
        "falsification_test": _s(
            "A falsifier of the unconditional bound is an explicit positive nontrivial cycle with fewer than 971 odd steps. "
            "The executable check we actually run is the certificate replay, which would fail if the numeric obstruction were wrong. "
            "An exhaustive search for such a cycle was not run and is not claimed.",
            "python3 -m humanlean falsify collatz-cycle-bound",
        ),
    }
    c.update(_common_checker())
    c.update(_not_statistical())
    # Stamp forgery stays open in _common_checker until a live stamp verifies.
    # Collatz-specific kernel note is already the shared one.
    return c


COVERAGE = {
    "arith-double": arith,
    "comb-pigeon": comb,
    "cond-checked": cond,
    "collatz-cycle-bound": collatz,
}


def coverage_for(claim_id: str) -> dict:
    return COVERAGE[claim_id]()


def missing_classes(claim_id: str, class_ids: list[str]) -> list[str]:
    got = coverage_for(claim_id)
    return [cid for cid in class_ids if cid not in got]


def extra_classes(claim_id: str, class_ids: list[str]) -> list[str]:
    allowed = set(class_ids)
    return [cid for cid in coverage_for(claim_id) if cid not in allowed]

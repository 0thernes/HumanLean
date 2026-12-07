"""Every disproof term from docs/source/ALEX_DISPROOF_LEXICON.txt, plus the
checker-trust attacks HumanLean already runs. One entry each. Nothing merged.

Lexicon URLs are agent-asserted until docs/source/lexicon-urls.json says otherwise.
"""

from __future__ import annotations

S, NA, O = "survived", "not_applicable", "open"


def E(i, family, term, definition, defense, aliases=()):
    return {
        "id": i,
        "family": family,
        "term": term,
        "aliases": list(aliases),
        "definition": definition,
        "defense": defense,
        "source_status": "agent-asserted",
    }


ENTRIES = [
    E("disproof", "method", "Disproof",
      "Showing a statement is false, or the evidence used to do so. In logic this is a proof of the negation.",
      "HumanLean publishes the negation as a refutation bounty and does not treat an unproved negation as a result."),
    E("refutation", "rhetoric", "Refutation",
      "Completely showing an opposing argument is wrong. The lexicon also lists it as a synonym of disproof, stronger than a rebuttal.",
      "A refutation of a HumanLean claim is a kernel-checked proof of the bounty statement, not a prose objection."),
    E("rebuttal", "rhetoric", "Rebuttal",
      "Evidence or argument offered to contradict a claim. The lexicon ranks it weaker than refutation.",
      "Narrative ledger entries marked rebutted must name a Lean theorem. Prose alone is not a rebuttal."),
    E("counterevidence", "rhetoric", "Counterevidence",
      "Evidence offered against a claim, listed as a synonym of disproof.",
      "Counterevidence against a formal claim has to be a counterexample, a broken lemma, or a failed check in the ledger."),
    E("falsification", "philosophy", "Falsification",
      "Showing a hypothesis or model is false by a named observation or test. Also a proof-status word in the lexicon.",
      "Each claim names a falsifying observation and a command. A clean run is unrefuted on that command, not a guarantee."),
    E("confutation", "rhetoric", "Confutation",
      "Overwhelming an argument so thoroughly that it is silenced. A rhetorical grade of refutation, not a formal method.",
      "HumanLean does not claim confutation. The formal bar is a proof of the negation or a failed check."),
    E("disproof_by_counterexample", "method", "Disproof by counterexample",
      "One object inside a universal claim's domain where the claim fails. The lexicon's example is that 2 is prime and even.",
      "Universal claims are either kernel-checked for every element, or searched on a stated finite range."),
    E("counterexample", "object", "Counterexample",
      "The specific object that breaks a general rule.",
      "The falsify command looks for one. A kernel proof is a certificate that none exists inside the stated domain."),
    E("disproof_by_contradiction", "method", "Disproof by contradiction",
      "Assume the claim and derive an impossibility such as 1 = 0.",
      "Where a proof uses contradiction, the kernel checks the term. Prose reductios are not accepted as proofs."),
    E("reductio_ad_absurdum", "method", "Reductio ad absurdum",
      "The lexicon's Latin name for disproof by contradiction.",
      "Same bar as disproof by contradiction: a kernel term, not a story."),
    E("proof_by_contradiction", "method", "Proof by contradiction",
      "The lexicon's name for showing a claim false by assuming it and reaching an impossibility.",
      "Recorded separately from reductio so the name is not dropped. The check is the same kernel bar."),
    E("proof_of_negation", "method", "Proof of negation",
      "A direct proof of ¬P. The lexicon associates it especially with existence claims.",
      "Adversarial modules prove negations of perturbed statements. The bounty is ¬P for the claim itself, left open."),
    E("disproof_by_contrapositive", "method", "Disproof by contrapositive",
      "For 'if P then Q', show Q can be false while P is true.",
      "None of the certified statements is established by an unverified contrapositive reformulation."),
    E("fallacy", "proof_flaw", "Fallacy",
      "A flaw in reasoning that makes an argument invalid even if the conclusion happens to be true.",
      "Statement-fidelity notes pair the English sentence with the formal type so a true-by-coincidence reading has to survive the type."),
    E("sophism", "proof_flaw", "Sophism",
      "The lexicon's pair-term for a hidden fallacy, with dividing by zero as the stock example.",
      "Kept as its own entry. The check is the same fidelity and kernel bar as fallacy; dividing by zero is not a step we use."),
    E("conjecture", "status", "Conjecture",
      "An unproved statement suspected to be true, until a proof or a disproof.",
      "The Collatz conjecture is labeled conjectured. The cycle bounds are not labeled as a proof of it."),
    E("pathological_example", "object", "Pathological example",
      "An object built to break a rule that ordinary examples survive.",
      "Nearby monsters are separate tests: base 5 against the Collatz shape, and the swapped pigeon."),
    E("monster", "object", "Monster",
      "The lexicon's other name for a pathological example.",
      "Separate entry. The Collatz monster test is the base-5 shape, not a claim that every monster was enumerated."),
    E("edge_case", "object", "Edge case",
      "An extreme input, such as 0, where a formula breaks.",
      "Endpoints that appear in the statement are instantiated: n = 0, the bound 8, the trivial Collatz cycle."),
    E("corner_case", "object", "Corner case",
      "The lexicon's other name for an edge case, including infinity and the empty set.",
      "Separate entry. Infinity and the empty set are N/A where the statement is about Nat or Fin."),
    E("vacuous_truth", "proof_flaw", "Vacuous truth",
      "A conditional that is true only because its hypothesis is impossible. The lexicon's picture is 'all unicorns are purple'.",
      "Non-vacuity theorems show hypotheses that are satisfiable. An external hypothesis that is not witnessed stays open."),
    E("antinomy", "object", "Antinomy",
      "Two rules that contradict each other and expose a bad assumption. Russell's paradox is the lexicon's case.",
      "No claim uses unrestricted comprehension. An antinomy in the cited sources would be a watch hit."),
    E("paradox", "object", "Paradox",
      "The lexicon's pair-term for antinomy: two valid-looking proofs that contradict.",
      "Separate entry. The claims are single formal statements, not a pair of competing proofs."),
    E("lemma", "proof_flaw", "Lemma",
      "A smaller result used to prove a theorem.",
      "Lemmas a claim rests on are nodes in the argument graph. lake build checks the ones in this repo."),
    E("theorem", "proof_flaw", "Theorem",
      "The main proved statement a lemma supports.",
      "The comparator checks that the proved theorem is the challenged statement, not a nearby one."),
    E("corollary", "proof_flaw", "Corollary",
      "An easy consequence of a theorem. It falls if the theorem falls.",
      "two_plus_two is a finite corollary of the doubling identity and is proved on its own, not assumed."),
    E("lemma_collapse", "proof_flaw", "Lemma/theorem/corollary collapse",
      "If a lemma is false, every theorem and corollary that uses it is unsupported.",
      "Blast radius walks depends_on edges from a tainted lemma to the claims that rest on it."),
    E("non_sequitur", "proof_flaw", "Non-sequitur",
      "A step whose conclusion does not follow from the previous steps.",
      "lake build is the check that the formal steps follow. It is one kernel, not an independent replay."),
    E("circular_reasoning", "proof_flaw", "Circular reasoning",
      "Using the claim as one of its own hypotheses.",
      "Conditional claims name the hypothesis. The unconditional Collatz bound does not assume that every orbit reaches 1."),
    E("petitio_principii", "proof_flaw", "Petitio principii",
      "The lexicon's Latin name for circular reasoning.",
      "Separate name, same check as circular reasoning."),
    E("countermodel", "method", "Countermodel",
      "A whole structure in which the axioms hold and the claimed theorem fails.",
      "Where the domain is a concrete type, a countermodel is a concrete element. Nonstandard models are not claimed."),
    E("minimal_counterexample", "method", "Minimal counterexample",
      "A smallest or simplest counterexample. The lexicon ties it to proof by minimal counterexample.",
      "Finite domains decide every element. The Collatz element lower bound is the minimality lemma the cycle theorem uses."),
    E("infinite_descent", "method", "Infinite descent",
      "The lexicon's name for the technique whose key step is a minimal counterexample.",
      "Not used as a prose method. A dependency on a descent lemma is either kernel-checked or marked open if not reimplemented."),
    E("proof_by_minimal_counterexample", "method", "Proof by minimal counterexample",
      "Assume a counterexample, pass to a least one, and derive a contradiction.",
      "Separate from the object 'minimal counterexample'. HumanLean does not accept this pattern unless the kernel checks it."),
    E("certificate_of_nonexistence", "method", "Certificate of non-existence",
      "Data that lets someone else check that no solution exists.",
      "A kernel-checked proof of a universal claim is that certificate for its domain. Conditional claims say so."),
    E("refutation_certificate", "method", "Refutation certificate",
      "The lexicon's other name for a machine-checkable disproof.",
      "The bounty is the slot where a refutation certificate would land. None is shipped."),
    E("unsatisfiability", "method", "Unsatisfiability (UNSAT)",
      "A set of constraints cannot hold simultaneously.",
      "Finite Boolean claims are decided by the kernel. No DRAT or LRAT proof is produced."),
    E("inconsistency", "foundations", "Inconsistency",
      "A system proves both P and ¬P.",
      "The axiom audit lists axioms. It does not prove Lean consistent."),
    E("nonconstructive_disproof", "method", "Non-constructive disproof",
      "A proof that a counterexample exists somewhere without exhibiting it.",
      "The lexicon warns against witness-free disproofs. The bounty demands an existence proof the kernel can check; we do not supply a non-constructive disproof of Collatz."),
    E("degenerate_case", "object", "Degenerate case",
      "A limit where an object collapses, such as a triangle of area zero, and formulas break unless excluded.",
      "Degenerate inputs that sit in the statement are hypotheses or tested endpoints, not silent omissions."),
    E("obstruction", "method", "Obstruction",
      "An algebraic or topological quantity whose being nonzero rules a construction out.",
      "The Collatz obstruction is the Farey inequality. Toy claims do not use an obstruction."),
    E("blow_up", "method", "Blow-up",
      "A solution becoming infinite in finite time, used as a disproof of global smoothness.",
      "None of these statements is a PDE existence theorem."),
    E("singularity", "method", "Singularity",
      "The lexicon's pair-term for blow-up.",
      "Separate entry. No division by zero and no singular limit is in the certified statements."),
    E("no_go_theorem", "method", "No-go theorem",
      "A theorem that an entire desired situation is impossible. The lexicon names Bell and Arrow.",
      "HumanLean states no no-go theorem. Bell and Arrow are not results of this repo."),
    E("impossibility_proof", "method", "Impossibility proof",
      "A proof that a construction cannot be done under the stated rules, such as angle trisection by compass and straightedge.",
      "The cycle bounds are lower bounds, not an impossibility proof of a nontrivial cycle, and not a proof of Collatz."),
    E("resolution_refutation", "method", "Resolution refutation",
      "A clause proof that ends in the empty clause.",
      "Not produced. Finite checks are decide +kernel. A DRAT/LRAT pipeline is a roadmap item, not a result."),
    E("falsifying_assignment", "method", "Falsifying assignment",
      "A truth assignment that makes a Boolean formula false.",
      "Perturbed Boolean statements are decided false: 2+2=5, the pigeon conjunction, a tampered Collatz mantissa."),
    E("counter_assignment", "method", "Counter-assignment",
      "The lexicon's other name for a falsifying assignment.",
      "Separate entry, same decided examples."),
    E("forcing", "foundations", "Forcing",
      "Cohen's method of building a model where a statement fails, used to show unprovability from the axioms.",
      "No forcing argument is claimed, and none of these statements is an independence result."),
    E("invariant_obstruction", "method", "Invariant obstruction",
      "An invariant whose value rules a deformation or construction out.",
      "The Farey pair is the Collatz invariant obstruction. It is not a characteristic class."),
    E("characteristic_class", "method", "Characteristic class",
      "The lexicon's topological fingerprint: different fingerprints mean one space does not deform into the other.",
      "No topological classification is claimed."),
    E("infeasibility_certificate", "method", "Infeasibility certificate",
      "A certificate that a constraint system has no solution.",
      "No linear program is solved here."),
    E("farkas_lemma", "method", "Farkas' lemma",
      "The lexicon's named source of infeasibility certificates for linear inequalities.",
      "Separate from the generic certificate. Farkas is not invoked."),
    E("discrepancy", "object", "Discrepancy",
      "A measured failure of an object to meet an ideal pattern. Nonzero discrepancy disproves perfection.",
      "No discrepancy bound is claimed."),
    E("defect", "object", "Defect",
      "The lexicon's pair-term for discrepancy.",
      "Separate entry. No defect statistic is claimed."),
    E("refutation_tree", "method", "Refutation tree",
      "A branching case tree that is a disproof when every branch closes.",
      "Not constructed. The pigeon proof is a finite case split checked by decide, not a tableau export."),
    E("semantic_tableau", "method", "Semantic tableau",
      "The lexicon's other name for a refutation tree.",
      "Separate entry. No tableau is exported."),
    E("witness_to_negation", "method", "Witness to a negation",
      "A concrete object plus a proof that the predicate fails there. The constructive way to refute a universal claim.",
      "Perturbed universals have witnesses: n = 1 for tripling, the always-false checker, distinct Fin values."),
    E("inhabitation_of_bottom", "method", "Inhabitation of the bottom type",
      "In Lean, Coq, or Agda, a term of P → False is a disproof of P.",
      "Adversarial theorems are such terms for the perturbed statements. The bounty asks for one for the claim itself and does not contain it."),
    E("bottom_type", "method", "Bottom type (⊥)",
      "The empty type the lexicon calls Bottom, used as falsum in type-theoretic proof assistants.",
      "Separate entry so ⊥ is not folded into the inhabitation method. Lean's False is the type we use."),
    E("negative_result", "status", "Negative result",
      "A proof that a sought pattern or algorithm does not exist.",
      "The cycle bounds are negative only about short cycles. They are not a negative result on Collatz itself."),
    E("falsum", "method", "Falsum",
      "The lexicon's name for a statement false under every interpretation, the end of a classical contradiction.",
      "We do not derive an unconditional falsum. sorryAx is rejected so a fake falsum cannot hide in a hole."),
    E("contradictory_proposition", "object", "Contradictory proposition",
      "One of a pair of statements whose truth values are opposites.",
      "The bounty is the contradictory of the claim. It is stated and unproved."),
    E("antilogous_proposition", "object", "Antilogous proposition",
      "The lexicon's classical name for the other side of a contradictory pair.",
      "Separate entry. Same bounty."),
    E("counter_instance", "object", "Counter-instance",
      "An older name for a counterexample to a universally quantified predicate.",
      "Separate entry. Same search and kernel bar as counterexample."),
    E("undecidable_statement", "foundations", "Undecidable statement",
      "A statement the lexicon says cannot be proved or refuted from the stated rules.",
      "No undecidability theorem is claimed. Collatz is not labeled undecidable."),
    E("independent_statement", "foundations", "Independent statement",
      "The lexicon's example is the Continuum Hypothesis: true in some models, false in others.",
      "No independence from ZFC or from Lean's axioms is claimed."),
    E("continuum_hypothesis", "case_study", "Continuum hypothesis",
      "The lexicon's example of an independent statement.",
      "Not a claim of this repository."),
    E("barrier_theorem", "barrier", "Barrier theorem",
      "A result that a family of proof methods cannot solve a problem.",
      "No barrier theorem is formalized here. Hard-problem claims must say which barriers they do not cross."),
    E("relativization_barrier", "barrier", "Relativization barrier",
      "Baker–Gill–Solovay: diagonalization relativizes, and oracles exist on both sides of P versus NP, so diagonalization will not settle it.",
      "These claims do not use diagonalization and do not claim to separate P from NP."),
    E("natural_proofs_barrier", "barrier", "Natural proofs barrier",
      "Razborov–Rudich: natural combinatorial proofs of circuit lower bounds would break one-way functions.",
      "No circuit lower bound is claimed."),
    E("algebrization_barrier", "barrier", "Algebrization barrier",
      "Aaronson–Wigderson: arithmetization does not by itself escape the relativization barrier for P versus NP.",
      "No arithmetization of a complexity class is claimed."),
    E("conditional_lower_bound", "barrier", "Conditional lower bound",
      "A theorem of the form 'a fast algorithm for X would refute a named hypothesis'.",
      "The Barina bound is conditional on hver, which is a verification hypothesis, not SETH. It is labeled conditional."),
    E("seth", "barrier", "SETH-hardness",
      "The lexicon's example of a conditional lower bound from the Strong Exponential Time Hypothesis.",
      "SETH is not assumed and not concluded."),
    E("neuro_symbolic_search", "tool", "Neuro-symbolic counterexample search",
      "The lexicon's picture of an LLM proposing patterns and a SAT or SMT solver checking them, including against Erdős problems.",
      "Not run. A kernel proof is not a substitute search log, and a missing search is recorded as open where a search could still matter."),
    E("proof_assistant_formalization", "tool", "Proof-assistant formalization",
      "Translating a proof into Lean, Coq, or Isabelle so a kernel can find a hidden gap.",
      "The certified claims are Lean 4 formalizations on v4.35.0. That is the defense, not an independent second kernel."),
    E("lean4", "tool", "Lean 4",
      "The proof assistant named in the lexicon and pinned in this repository.",
      "lean-toolchain is leanprover/lean4:v4.35.0. lake build runs that kernel."),
    E("coq", "tool", "Coq",
      "A proof assistant the lexicon names beside Lean.",
      "Not used. A Coq check is not claimed."),
    E("isabelle", "tool", "Isabelle",
      "A proof assistant the lexicon names beside Lean.",
      "Not used."),
    E("agda", "tool", "Agda",
      "Named in the lexicon next to bottom-type inhabitation.",
      "Not used."),
    E("alphaevolve", "tool", "AlphaEvolve / RL refutation",
      "The lexicon's name for training a searcher that is rewarded for pushing a construction toward breaking a bound.",
      "Not run."),
    E("sat_smt", "tool", "SAT/SMT solver",
      "The checking half of the lexicon's neuro-symbolic picture.",
      "Not run. decide +kernel is not a SAT solver and does not emit DRAT."),
    E("frontiermath", "tool", "Epoch AI FrontierMath",
      "A benchmark the lexicon cites for frontier automated disproof. The citation URLs are not API-verified here.",
      "Not used, and not a dependency of any claim."),
    E("blow_up_criteria", "method", "Blow-up criteria",
      "The lexicon's Navier–Stokes weapon: a finite-time blow-up would refute global smoothness.",
      "Not a fluid-dynamics claim."),
    E("zero_free_region", "method", "Zero-free region",
      "A region of the complex plane with no zeta zeros. The lexicon ties it to attacks on the Riemann hypothesis.",
      "Not an analytic-number-theory claim."),
    E("off_line_zero", "object", "Off-line zero",
      "A nontrivial zeta zero whose real part is not 1/2. One such zero would disprove the Riemann hypothesis.",
      "Not claimed, and no zero was computed."),
    E("independence_zfc", "foundations", "Independence (ZFC)",
      "Unprovability and unrefutability from the Zermelo–Fraenkel axioms with choice.",
      "Not claimed. The Lean axiom audit is not a ZFC independence proof."),
    E("minimal_criminal", "method", "Minimal criminal",
      "The lexicon's graph-theory name for a least counterexample, associated with the Four Color Theorem.",
      "Not the method of these proofs. The Collatz element bound is a different lemma and is named as such."),
    E("minimal_counterexample_induction", "method", "Minimal counterexample induction",
      "Assume a least failure and derive that it cannot be least.",
      "Not the written method of the toy proofs. Not claimed as a formalized scheme for Collatz."),
    E("proof_theory", "field", "Proof theory and metamathematics",
      "The lexicon's name for mathematics about proofs: how strong a disproof has to be, and what is unsolvable.",
      "This repository is a certificate system, not a contribution to proof theory."),
    E("metamathematics", "field", "Metamathematics",
      "Listed with proof theory in the lexicon. Kept separate so the name is not dropped.",
      "No metamathematical completeness or ordinal analysis is claimed."),
    E("reverse_mathematics", "field", "Reverse mathematics",
      "Starting from a theorem and finding the weakest axioms that prove it.",
      "The hypothesis table records which named hypotheses are used. It is not a reverse-mathematics calibration."),
    E("computability_theory", "field", "Computability theory",
      "The lexicon's field for what is solvable at all.",
      "No computability classification of Collatz is claimed."),
    E("complexity_theory", "field", "Complexity theory",
      "The lexicon's field for barriers and speed limits of algorithms.",
      "No complexity separation is claimed."),
    E("automated_reasoning", "field", "Automated reasoning and formal verification",
      "The lexicon's field for Lean and SAT solvers used to hunt counterexamples and gaps.",
      "HumanLean is a small piece of that practice. It does not claim a new automated-reasoning theorem."),
    E("russell_paradox", "case_study", "Russell's paradox",
      "The lexicon's 1901 counterexample to Frege's comprehension: the set of sets that do not contain themselves.",
      "Not an attack on these statements. It is why the checker-trust and foundation entries stay honest about what we did not prove."),
    E("barber_paradox", "case_study", "Barber paradox",
      "The lexicon's telling of Russell's paradox: a barber who shaves exactly those who do not shave themselves.",
      "Illustration only. Not a claim."),
    E("frege_basic_laws", "case_study", "Frege's Basic Laws",
      "The lexicon's account of Frege receiving Russell's letter as volume 2 went to press, and the appendix on a shaken foundation.",
      "The quoted appendix sentence is agent-asserted from the lexicon, not checked against a critical edition."),
    E("foundational_crisis", "case_study", "Foundational crisis",
      "The lexicon's name for the aftermath: naive comprehension replaced by ZFC.",
      "Historical frame. These claims are not a foundation."),
    E("zfc", "foundations", "ZFC",
      "Zermelo–Fraenkel set theory with choice, which the lexicon presents as the repair for naive comprehension.",
      "Lean's kernel is not identified with a particular ZFC formalization here."),
    E("goedel_incompleteness", "case_study", "Gödel's incompleteness theorems",
      "The lexicon's 1931 theorems, described there as showing mathematics cannot be complete in the stated sense. That description is agent-asserted.",
      "Not a result of this repository, and not a license to call Collatz undecidable."),
    E("fermat_numbers", "case_study", "Fermat numbers",
      "The lexicon says 2^5+1 = 33 is composite and thereby disproves Fermat's conjecture on 2^(2^n)+1. That inference is wrong. See the erratum file.",
      "The arithmetic of 33 and of F5 = 641 × 6700417 is checked. The historical sentence is not used as a premise of any claim."),
    E("bell_theorem", "case_study", "Bell's theorem",
      "The lexicon's example of a no-go theorem.",
      "Not proved here and not a dependency."),
    E("arrow_theorem", "case_study", "Arrow's impossibility theorem",
      "The lexicon's other example of a no-go theorem.",
      "Not proved here and not a dependency."),
    E("angle_trisection", "case_study", "Angle trisection",
      "The lexicon's example of an impossibility proof: trisecting an arbitrary angle with compass and straightedge.",
      "Not a claim."),
    E("four_color", "case_study", "Four Color Theorem",
      "The lexicon's home for the phrase minimal criminal.",
      "Not a claim, and not the method of the cycle bound."),
    E("baker_gill_solovay", "case_study", "Baker–Gill–Solovay",
      "The lexicon's citation for the relativization barrier. The URLs are not API-verified.",
      "Named so the barrier entry has a source. Not a dependency."),
    E("razborov_rudich", "case_study", "Razborov–Rudich",
      "The lexicon's citation for natural proofs.",
      "Not a dependency."),
    E("aaronson_wigderson", "case_study", "Aaronson–Wigderson",
      "The lexicon's citation for algebrization.",
      "Not a dependency."),
    E("erdos_problems", "case_study", "Erdős problems",
      "The lexicon's example target of neuro-symbolic counterexample search.",
      "Not attacked here."),
    E("navier_stokes", "case_study", "Navier–Stokes",
      "The lexicon's example of a blow-up criterion.",
      "Not a claim."),
    E("riemann_hypothesis", "case_study", "Riemann hypothesis",
      "The lexicon's example of an off-line zero as a one-point disproof.",
      "Not a claim."),
    E("p_vs_np", "case_study", "P versus NP",
      "The lexicon's running example for barrier theorems.",
      "Not a claim."),
    E("erratum", "publishing", "Erratum",
      "A publisher or printer correction that does not change the mathematics. Plural errata. Not a disproof.",
      "Crossref update and relation fields are watched. A fatal logic error is not to be laundered as an erratum."),
    E("errata", "publishing", "Errata",
      "The plural the lexicon pairs with erratum.",
      "Separate entry. Same watch."),
    E("corrigendum", "publishing", "Corrigendum",
      "An author correction that does not ruin the main conclusion. Plural corrigenda.",
      "Watched via Crossref. A disproof of a main theorem is a retraction, not a corrigendum."),
    E("corrigenda", "publishing", "Corrigenda",
      "The plural.",
      "Separate entry. Same watch."),
    E("addendum", "publishing", "Addendum",
      "Material added after publication that is not an error fix. Plural addenda.",
      "Watched. An addendum that changes a used statement is a blast-radius event."),
    E("addenda", "publishing", "Addenda",
      "The plural.",
      "Separate entry. Same watch."),
    E("expression_of_concern", "publishing", "Expression of concern",
      "An editor's warning that a paper is under investigation.",
      "Watched via Crossref relations. Absence in one snapshot is not a permanent clean bill."),
    E("retraction", "publishing", "Retraction",
      "Withdrawal of a paper because a fatal flaw or a disproof destroyed the main result.",
      "Watched. An accepted narrative attack downgrades the claim instead of being answered with an erratum."),
    E("emendation", "publishing", "Emendation",
      "A scholarly restoration of what an author is thought to have meant in a corrupted text.",
      "We do not emend the lexicon. The 2^5+1 mistake is annotated beside it."),
    E("sic", "publishing", "Sic",
      "A mark that a peculiarity was in the quoted source.",
      "The lexicon is quoted byte-for-byte. The erratum file is the sic, outside his text."),
    E("stet", "publishing", "Stet",
      "An instruction to let a challenged reading stand.",
      "Nothing in a claim history is stetted by deletion. Corrections are appended."),
    E("dele", "publishing", "Dele",
      "A proofreader's delete mark.",
      "Claim history is append-only. Records are not deleted."),
    E("rectification", "publishing", "Rectification",
      "A formal correction of a record so it matches the intent.",
      "A rectification of a certificate is a new stamped history record, not a silent rewrite."),
    E("exoneration", "rhetoric", "Exoneration",
      "Clearing a theory after a failed disproof.",
      "Surviving a listed check is not exoneration. The status word is unrefuted, and it is not a guarantee."),
    E("vindication", "rhetoric", "Vindication",
      "The lexicon's pair-term for exoneration.",
      "Separate entry. Same refusal to upgrade a survived check into vindication."),
    E("fuzzing", "cs", "Fuzzing",
      "Throwing malformed inputs at a program to hunt a counterexample.",
      "No fuzzer was run. Finite searches are enumerated ranges, not fuzz campaigns."),
    E("regression", "cs", "Regression",
      "A previously working check that breaks after a change.",
      "Unit tests and lake build are the regression gate for this revision."),
    E("deprecation", "cs", "Deprecation",
      "Marking a feature unsafe to rely on. The lexicon calls it a soft retraction.",
      "No certified claim is deprecated. A future deprecation has to be an appended history record."),
    E("hotfix", "cs", "Hotfix",
      "A rapid fix to a live flaw. The lexicon compares it to a corrigendum.",
      "No hotfix is claimed. A repair would be a new commit and a new certificate, with the old one left in history."),
    E("patch", "cs", "Patch",
      "The lexicon's pair-term for hotfix.",
      "Separate entry. Same rule."),
    E("invariant", "cs", "Invariant",
      "A condition that must hold in every state. A state where it fails disproves the algorithm.",
      "The Collatz Farey inequality is the invariant that is checked. Toy claims are equations, not state machines."),
    E("undefined_behavior", "cs", "Undefined behavior",
      "An input, such as division by zero, on which the language makes no promise.",
      "The certified statements do not divide. Nat and Int operations used here are defined."),
    E("falsifiability", "philosophy", "Falsifiability",
      "Popper's requirement: a claim is scientific only if some observation could refute it. The attribution is agent-asserted.",
      "Every claim names the observation and the command. That is the falsifiability record."),
    E("anomaly", "philosophy", "Anomaly",
      "An observation that does not fit the current theory.",
      "These claims are not experimental series. An anomalous cycle would be a counterexample, which is a different entry."),
    E("paradigm_shift", "philosophy", "Paradigm shift",
      "The lexicon's name for discarding a worldview after enough anomalies.",
      "Not claimed."),
    E("null_hypothesis", "philosophy", "Null hypothesis",
      "The default 'nothing special' assumption a statistical test tries to reject.",
      "No statistical test is claimed."),
    E("type_i_error", "philosophy", "Type I error",
      "Rejecting a true null: a false positive.",
      "No statistical test is claimed, so no Type I rate is stated."),
    E("type_ii_error", "philosophy", "Type II error",
      "Failing to reject a false null: a false negative.",
      "No statistical test is claimed, so no power is stated."),
    E("palimpsest", "archival", "Palimpsest",
      "A manuscript scraped and overwritten.",
      "History is append-only so a claim is not overwritten."),
    E("expurgation", "archival", "Expurgation",
      "Cutting passages out before republication.",
      "The lexicon is not expurgated. Claim records are not trimmed."),
    E("bowdlerization", "archival", "Bowdlerization",
      "Editing a text to remove what an editor finds improper. The lexicon names Thomas Bowdler. That attribution is agent-asserted.",
      "Not done to the lexicon or to the formal statements."),
    E("novation", "archival", "Novation",
      "Replacing a flawed contract with a new valid one.",
      "A revised claim is a new record that points at the old one, not a silent replacement."),
    E("repudiation", "archival", "Repudiation",
      "Rejecting the authority of a claim outright.",
      "An accepted attack repudiates the affected scope and downgrades the honesty label."),
    E("retractation", "archival", "Retractation",
      "The lexicon's older word for retraction, tied to Augustine reviewing his own writings. The historical claim is agent-asserted.",
      "Separate from journal retraction. A self-correction is an appended history record."),
    # Checker-trust attacks that the lexicon does not name and that this system still has to face.
    E("kernel_bug", "checker", "Kernel soundness bug",
      "A checker that accepts a false proof. lean4#14576, fixed in stable v4.32.2, is the recorded case. The nightly 4.34.0-2026-07-27 was vulnerable despite the higher version number.",
      "The pin is v4.35.0. Pre-fix stables and pre-fix nightlies are refused. No second kernel was run, so this stays open."),
    E("native_decide_extern", "checker", "native_decide / extern / implemented_by",
      "Reductions that leave the kernel's checked fragment or add a trusted foreign implementation.",
      "A comment-stripped scan fails the build's companion check if these tokens appear outside comments."),
    E("custom_axioms", "checker", "Custom axioms",
      "sorryAx, Lean.ofReduceBool, or any axiom outside propext, Classical.choice, and Quot.sound.",
      "VerifyAxioms.lean locks #print axioms with #guard_msgs. The Collatz headlines were re-printed on v4.35.0."),
    E("toolchain_tampering", "checker", "Toolchain tampering",
      "A changed lean-toolchain file or a replaced compiler binary.",
      "The toolchain file is hashed. The binary image is not pinned to a published tarball hash, so this stays open."),
    E("certificate_tampering", "checker", "Certificate tampering",
      "Editing a statement, a mantissa, or a certificate after the hash was taken.",
      "The verifier recomputes the manifest. A tampered Collatz mantissa is a theorem that the checker returns false."),
    E("stamp_forgery", "checker", "Timestamp forgery",
      "An OpenTimestamps proof or an RFC 3161 token that does not cover this manifest.",
      "Verification checks the digest inside the stamp. A missing stamp is pending, not a pass. Forgery that mismatches is a failure."),
    E("numeric_certificate", "computation", "Numeric certificate error",
      "A wrong mantissa, exponent, or Farey pair.",
      "Python recomputes the four Collatz anchors and the exact 2^18 powers."),
    E("overflow_off_by_one", "computation", "Overflow and off-by-one",
      "A strictness bug or a fixed-width wrap.",
      "Lean Nat is unbounded. The Collatz L = 2^18+1 identity is a theorem, and the 971 window is shown tight."),
    E("replay_disagreement", "computation", "Second-language disagreement",
      "An independent recomputation that does not match the certificate.",
      "The replay must match. Disagreement fails verification."),
    E("search_range_gap", "computation", "Search-range gap",
      "A finite check that skips an endpoint, a residue, or a block.",
      "Toy searches state their ranges. The Collatz 2^18 descent was not reimplemented in Python, so that dependency stays open."),
    E("misquoted_theorem", "source", "Misquoted theorem number",
      "Citing a numbered theorem the source does not contain.",
      "971 and the Barina-scale bounds are attributed to the Lean theorems and the replay, not to a numbered theorem of Eliahou or Barina."),
    E("agent_asserted_source", "source", "Agent-asserted source",
      "An identification of a paper or a theorem that an agent wrote and an API did not confirm.",
      "Lexicon URLs and the Euler-1732 attribution are agent-asserted. The match from Barina's abstract to the exact hypothesis hver is open."),
    E("statement_fidelity", "proof_flaw", "Statement fidelity",
      "The formal statement is not the English sentence a reader thinks was proved.",
      "Each claim has a fidelity note. The comparator checks Challenge and Solution types agree."),
    E("hidden_hypothesis", "proof_flaw", "Hidden or redundant hypothesis",
      "A hypothesis the prose omits, or one the conclusion does not need.",
      "Named hypotheses are in the type. Dropping hver on the toy conditional claim is false. Redundancy of Collatz hver is not proved."),
    E("broken_lemma", "proof_flaw", "Broken lemma",
      "A cited lemma is false, retracted, or not the lemma the proof uses.",
      "Blast radius plus lake build. No known break. A future erratum propagates."),
    E("strawman", "rhetoric", "Strawman",
      "Refuting a weaker or different claim than the one stated.",
      "The bounty is the negation of the formal statement, not of a caricature. The fidelity note is the check."),
    E("debunking", "rhetoric", "Debunking",
      "Exposing a popular claim as overstated.",
      "Calling the cycle bound a proof of Collatz would be the overstatement. The claim text forbids that upgrade."),
    E("impeachment", "rhetoric", "Impeachment of a source",
      "Showing a witness or a citation is unreliable.",
      "Agent-asserted identifications are already impeached to the status open. API-checked bibliographic records are not treated as full-text verification."),
]


def by_id():
    return {e["id"]: e for e in ENTRIES}


OVERRIDES = {
    "arith-double": {
        "disproof_by_counterexample": (S, "No n in 0..5000 fails, and double_add is kernel-checked.", "python3 -m humanlean falsify arith-double"),
        "counterexample": (S, "Same search. A hit would be the counterexample.", "python3 -m humanlean falsify arith-double"),
        "counter_instance": (S, "Same search, read as a counter-instance of the universal formula.", "python3 -m humanlean falsify arith-double"),
        "witness_to_negation": (S, "n = 1 witnesses the negation of the tripling perturbation.", "HumanLean.Adversarial.not_double_eq_triple"),
        "proof_of_negation": (S, "not_double_eq_triple is a term of the perturbed negation. The bounty not_double_add is unproved.", "HumanLean.Adversarial.not_double_eq_triple"),
        "inhabitation_of_bottom": (S, "not_double_eq_triple inhabits the negation of the perturbed claim.", "HumanLean.Adversarial.not_double_eq_triple"),
        "falsifying_assignment": (S, "2 + 2 = 5 is decided false.", "HumanLean.Adversarial.not_two_plus_two_eq_five"),
        "counter_assignment": (S, "Same decided inequality.", "HumanLean.Adversarial.not_two_plus_two_eq_five"),
        "vacuous_truth": (S, "No hypothesis. nv_double exhibits n = 2.", "HumanLean.NonVacuity.nv_double"),
        "edge_case": (S, "n = 0 is inside the falsify range and the theorem.", "python3 -m humanlean falsify arith-double"),
        "non_sequitur": (S, "lake build checks the proof term.", "lake build"),
        "circular_reasoning": (S, "The proof is omega, not an assumption of the theorem.", "HumanLean.Arithmetic.double_add"),
        "petitio_principii": (S, "Same as circular reasoning.", "HumanLean.Arithmetic.double_add"),
        "statement_fidelity": (S, "The English sentence is the equation in the type.", "claims/arith-double/STATEMENT_FIDELITY.md"),
        "fallacy": (S, "The type is the sentence. There is no extra informal step.", "claims/arith-double/STATEMENT_FIDELITY.md"),
        "sophism": (S, "No division. The identity is kernel-checked.", "HumanLean.Arithmetic.double_add"),
        "certificate_of_nonexistence": (S, "double_add is a certificate that no counterexample exists in Nat.", "HumanLean.Arithmetic.double_add"),
        "numeric_certificate": (S, "two_plus_two is decide +kernel.", "HumanLean.Arithmetic.two_plus_two"),
        "overflow_off_by_one": (S, "Nat and Python int do not wrap. The search includes both endpoints.", "python3 -m humanlean falsify arith-double"),
        "replay_disagreement": (S, "Python agrees on 0..5000.", "python3 -m humanlean falsify arith-double"),
        "falsifiability": (S, "A falsifier is a natural n with n + n ≠ 2 * n.", "python3 -m humanlean falsify arith-double"),
        "falsification": (S, "The falsify command is that test.", "python3 -m humanlean falsify arith-double"),
        "corollary": (S, "two_plus_two is proved, not assumed from double_add.", "HumanLean.Arithmetic.two_plus_two"),
        "regression": (S, "tests/test_humanlean.py and lake build cover this claim.", "python3 -m unittest tests/test_humanlean.py"),
        "proof_assistant_formalization": (S, "The claim is a Lean 4 proof.", "lake build"),
        "lean4": (S, "Pinned toolchain.", "lean-toolchain"),
        "custom_axioms": (S, "#guard_msgs allows only the three axioms; this theorem uses propext and Quot.sound.", "VerifyAxioms.lean"),
        "native_decide_extern": (S, "Banned-token scan.", "python3 -m humanlean check-banned"),
        "certificate_tampering": (S, "Manifest recomputation.", "python3 -m humanlean verify"),
        "misquoted_theorem": (NA, "No external theorem is cited."),
        "hidden_hypothesis": (NA, "The statement has no hypotheses."),
        "debunking": (S, "The claim does not say anything beyond the identity.", "claims/arith-double/STATEMENT_FIDELITY.md"),
        "strawman": (S, "The bounty is the negation of that identity.", "RefutationChallenge.lean"),
        "conjecture": (NA, "This statement is proved, and it is not offered as a former conjecture."),
    },
    "comb-pigeon": {
        "disproof_by_counterexample": (S, "decide +kernel covers every triple in Fin 2.", "HumanLean.Combinatorial.pigeon"),
        "counterexample": (S, "A non-colliding triple would fail decide.", "HumanLean.Combinatorial.pigeon"),
        "counter_instance": (S, "Same finite domain.", "HumanLean.Combinatorial.pigeon"),
        "falsifying_assignment": (S, "The conjunctive strengthening is decided false.", "HumanLean.Adversarial.not_pigeon_conjunction"),
        "counter_assignment": (S, "Same.", "HumanLean.Adversarial.not_pigeon_conjunction"),
        "witness_to_negation": (S, "Two distinct values witness the swapped claim.", "HumanLean.Adversarial.not_swapped_pigeon"),
        "proof_of_negation": (S, "not_pigeon_conjunction and not_swapped_pigeon.", "HumanLean.Adversarial.not_swapped_pigeon"),
        "unsatisfiability": (S, "The negated pigeon formula on Fin 2 is decided unsatisfiable by the kernel, not by a DRAT proof.", "HumanLean.Combinatorial.pigeon"),
        "vacuous_truth": (S, "nv_pigeon applies the theorem to a constant function.", "HumanLean.NonVacuity.nv_pigeon"),
        "edge_case": (S, "The constant function is the extreme case and it collides.", "HumanLean.NonVacuity.nv_pigeon"),
        "search_range_gap": (S, "Python enumerates all 8 triples.", "python3 -m humanlean falsify comb-pigeon"),
        "replay_disagreement": (S, "Python agrees on all 8 triples.", "python3 -m humanlean falsify comb-pigeon"),
        "statement_fidelity": (S, "The fidelity note states the Fin encoding explicitly.", "claims/comb-pigeon/STATEMENT_FIDELITY.md"),
        "fallacy": (S, "The encoding is not a silent swap of 2 and 3. The swapped theorem is separate.", "HumanLean.Adversarial.not_swapped_pigeon"),
        "non_sequitur": (S, "lake build.", "lake build"),
        "falsifiability": (S, "A falsifier is a triple of values in Fin 2 with three distinct pairs unequal.", "python3 -m humanlean falsify comb-pigeon"),
        "proof_assistant_formalization": (S, "Lean 4.", "lake build"),
        "lean4": (S, "Pinned.", "lean-toolchain"),
        "custom_axioms": (S, "pigeon depends on no axioms.", "VerifyAxioms.lean"),
        "certificate_of_nonexistence": (S, "The decide proof is a certificate that no non-colliding triple exists.", "HumanLean.Combinatorial.pigeon"),
        "strawman": (S, "not_pigeon is the negation of the decided statement.", "RefutationChallenge.lean"),
        "hidden_hypothesis": (NA, "No hypothesis."),
        "misquoted_theorem": (NA, "No external theorem."),
    },
    "cond-checked": {
        "disproof_by_counterexample": (S, "A counterexample would be an ok that meets Checked 8 and fails at 8. at_bound forbids it.", "HumanLean.Conditional.at_bound"),
        "counterexample": (S, "Same implication.", "HumanLean.Conditional.at_bound"),
        "countermodel": (S, "The always-false checker is a countermodel of the claim with hver dropped.", "HumanLean.Adversarial.adv_drop_hver"),
        "witness_to_negation": (S, "That checker witnesses the unconditioned negation.", "HumanLean.Adversarial.adv_drop_hver"),
        "proof_of_negation": (S, "adv_drop_hver.", "HumanLean.Adversarial.adv_drop_hver"),
        "vacuous_truth": (S, "nv_checked shows Checked 8 is satisfiable.", "HumanLean.NonVacuity.nv_checked"),
        "hidden_hypothesis": (S, "Dropping hver is false, so the hypothesis is necessary and it is named.", "HumanLean.Adversarial.adv_drop_hver"),
        "circular_reasoning": (S, "hver is a hypothesis, not a use of the conclusion.", "HumanLean.Conditional.at_bound"),
        "conditional_lower_bound": (S, "The honesty label is conditional and the hypothesis is named. It is not a complexity hypothesis.", "claims/cond-checked/claim.json"),
        "statement_fidelity": (S, "The English claim says conditional on hver.", "claims/cond-checked/STATEMENT_FIDELITY.md"),
        "falsifiability": (S, "Refute it by an ok that is checked up to 8 and false at 8.", "python3 -m humanlean falsify cond-checked"),
        "edge_case": (S, "The index 8 is the endpoint of n ≤ 8.", "HumanLean.Conditional.at_bound"),
        "proof_assistant_formalization": (S, "Lean 4.", "lake build"),
        "lean4": (S, "Pinned.", "lean-toolchain"),
        "strawman": (S, "not_at_bound is the negation, including hver.", "RefutationChallenge.lean"),
        "misquoted_theorem": (NA, "No external theorem."),
    },
    "collatz-cycle-bound": {
        "disproof_by_counterexample": (S, "A counterexample of the unconditional theorem is a positive nontrivial cycle with fewer than 971 odd steps or period under 1539. The kernel-checked theorem says there is none, given the 2^18 element lemma. The trivial cycle is excluded by hypothesis and is not banned by the certificate.", "FormalAtlas.collatz_nontrivial_cycle_odd_steps_ge_971_cf"),
        "counterexample": (S, "Same theorem. The bounty short_positive_cycle is that counterexample's existence, and it is open.", "bounty/CollatzRefutationChallenge.lean"),
        "counter_instance": (S, "Same. No counter-instance is in hand.", "FormalAtlas.collatz_nontrivial_cycle_odd_steps_ge_971_cf"),
        "minimal_counterexample": (S, "The element lower bound lemma is the minimality fact the cycle theorem uses, and lake build checks it.", "FormalAtlas.collatz_nontrivial_cycle_elements_gt_2pow18"),
        "witness_to_negation": (S, "The trivial cycle is exhibited and shown not to be a witness against the bound. No short nontrivial cycle is exhibited.", "FormalAtlas.ContFracTests.adv_cf_trivial_cycle_L1"),
        "proof_of_negation": (S, "Tampered and swapped certificates are proofs of those Boolean negations. The negation of the bound is the open bounty.", "FormalAtlas.ContFracTests.adv_cf_tampered_mantissa"),
        "inhabitation_of_bottom": (S, "The tampered-mantissa theorem is a term of a false certificate. The bound's negation is not inhabited here.", "FormalAtlas.ContFracTests.adv_cf_tampered_mantissa"),
        "falsifying_assignment": (S, "One flipped mantissa makes the checker return false.", "FormalAtlas.ContFracTests.adv_cf_tampered_mantissa"),
        "counter_assignment": (S, "Swapping the Farey pair makes the checker return false.", "FormalAtlas.ContFracTests.adv_cf_swapped_pair"),
        "vacuous_truth": (O, "The unconditional side has tight witnesses (nv_cf_best_upper_tight, nv_cf_window_665). Satisfiability of hver is not proved in Lean. If hver were false the conditional bound would be vacuous, so it stays conditional and this class stays open."),
        "edge_case": (S, "x > 0, x ≠ 1, x ≠ 2, d ≥ 1 are hypotheses. The trivial cycle is the edge that must not be excluded.", "FormalAtlas.ContFracTests.adv_cf_trivial_cycle_sandwich"),
        "degenerate_case": (S, "The trivial cycle is the degenerate cycle. The certificate does not exclude it.", "FormalAtlas.ContFracTests.adv_cf_trivial_cycle_L1"),
        "pathological_example": (S, "The shape a^306 < 2^485 fails for a = 5, by decide +kernel. Negative orbits are outside x > 0. This is not a full rerun of the argument on 5x+1.", "HumanLean.Adversarial.cert_shape_fails_for_five"),
        "monster": (S, "Same base-5 check. Not an enumeration of every monster.", "HumanLean.Adversarial.cert_shape_fails_for_five"),
        "obstruction": (S, "cf_best_upper_approx is the obstruction, and equality is attained at (485, 306).", "FormalAtlas.ContFracTests.nv_cf_best_upper_tight"),
        "invariant": (S, "The Farey inequality is the invariant the window uses.", "FormalAtlas.cf_best_upper_approx"),
        "invariant_obstruction": (S, "Same Farey obstruction. It is not a characteristic class.", "FormalAtlas.cf_best_upper_approx"),
        "circular_reasoning": (S, "The 971 theorem does not assume every orbit reaches 1. That is hver, and it appears only on the conditional theorems.", "signature of collatz_nontrivial_cycle_odd_steps_ge_971_cf"),
        "petitio_principii": (S, "Same signature check.", "signature of collatz_nontrivial_cycle_odd_steps_ge_971_cf"),
        "non_sequitur": (S, "lake build of the vendored project, including CollatzContFrac and its tests, succeeded on v4.35.0. The proofs were not edited.", "lake build in vendor/collatz-contfrac/atlas-lean"),
        "statement_fidelity": (S, "971 and 1539 match the unconditional conclusion. The larger pair matches the conditional conclusion. hver is named only there. Collatz is not the conclusion.", "claims/collatz-cycle-bound/STATEMENT_FIDELITY.md"),
        "fallacy": (S, "The prose says the bound is not a proof of Collatz, and the type agrees.", "claims/collatz-cycle-bound/STATEMENT_FIDELITY.md"),
        "sophism": (S, "The base is 3 in the certificate. The base-5 shape fails.", "HumanLean.Adversarial.cert_shape_fails_for_five"),
        "hidden_hypothesis": (S, "hver, positivity, and the exclusion of 1 and 2 are in the type. Whether hver is redundant is not proved; it is not hidden.", "claims/collatz-cycle-bound/Challenge.lean"),
        "conditional_lower_bound": (S, "The 2^71 bound is conditional on hver and labeled conditional. It is not a SETH reduction.", "FormalAtlas.collatz_nontrivial_cycle_odd_steps_ge_of_barina"),
        "conjecture": (S, "The conjecture node is labeled conjectured and is not implied by either bound.", "graph/argument_graph.json"),
        "negative_result": (S, "The result is negative about short cycles only. The fidelity note says so.", "claims/collatz-cycle-bound/STATEMENT_FIDELITY.md"),
        "impossibility_proof": (S, "Read as a warning: we do not claim impossibility of every nontrivial cycle, only a lower bound.", "claims/collatz-cycle-bound/STATEMENT_FIDELITY.md"),
        "certificate_of_nonexistence": (S, "The unconditional theorem is a certificate of non-existence for short cycles under its hypotheses. The conditional theorem is a certificate only given hver.", "FormalAtlas.collatz_nontrivial_cycle_odd_steps_ge_971_cf"),
        "numeric_certificate": (S, "Replay matches all four anchors. Exact integers check the 2^18 powers.", "python3 -m humanlean replay"),
        "replay_disagreement": (S, "Disagreement fails the verifier. This revision agrees.", "python3 -m humanlean replay"),
        "overflow_off_by_one": (S, "2^18+1 = 262145 is a theorem, and (1539, 971) still meets the sandwich, so the window is tight rather than slipped by one.", "HumanLean.Adversarial.successor_2pow18"),
        "search_range_gap": (O, "The Farey step has no per-length search gap. The 2^18 descent it depends on was kernel-checked and was not reimplemented in a second language."),
        "infinite_descent": (O, "The element lower bound is a finite descent certificate inside the vendored proof. HumanLean did not re-derive that descent outside Lean."),
        "barrier_theorem": (O, "No theorem here proves that the continued-fraction method cannot prove Collatz. The scope label says it does not. Scope labels are not barrier theorems."),
        "neuro_symbolic_search": (O, "No LLM-plus-solver search for a short cycle was run. The Lean proof is why one is not expected; that expectation is not a search log."),
        "alphaevolve": (O, "No reinforcement-learning search was run."),
        "fuzzing": (O, "No fuzzer was aimed at the certificate generator."),
        "agent_asserted_source": (O, "Crossref's abstract of 10.1007/s11227-025-07337-0 says the verification limit is 2^71. The paper's exact checked set was not extracted from the full text, so identifying it with hver is still open."),
        "misquoted_theorem": (S, "The numbers are not attributed to a numbered theorem. Eliahou is cited as the method's literature without a theorem number, because none was extracted. Barina is cited for the abstract sentence.", "claims/collatz-cycle-bound/sources/barina-2025.crossref.json"),
        "erratum": (S, "Stored Crossref records for the two DOIs had empty relation and update-to fields at certification. That is one snapshot.", "python3 -m humanlean watch"),
        "errata": (S, "Same snapshot.", "claims/collatz-cycle-bound/sources/eliahou-1993.crossref.json"),
        "corrigendum": (S, "No corrigendum relation in that snapshot.", "claims/collatz-cycle-bound/sources/eliahou-1993.crossref.json"),
        "corrigenda": (S, "Same snapshot.", "claims/collatz-cycle-bound/sources/eliahou-1993.crossref.json"),
        "addendum": (S, "No addendum relation in that snapshot.", "claims/collatz-cycle-bound/sources/barina-2025.crossref.json"),
        "addenda": (S, "Same snapshot.", "claims/collatz-cycle-bound/sources/barina-2025.crossref.json"),
        "expression_of_concern": (S, "No expression-of-concern relation in that snapshot. Crossref is not every editorial notice.", "claims/collatz-cycle-bound/sources/barina-2025.crossref.json"),
        "retraction": (S, "No retraction relation in that snapshot.", "claims/collatz-cycle-bound/sources/barina-2025.crossref.json"),
        "impeachment": (O, "The bibliographic records were fetched. The full-text identification of hver was not, so the source is not fully impeached and not fully cleared."),
        "debunking": (S, "The claim text refuses the popular upgrade from a cycle bound to a proof of Collatz.", "claims/collatz-cycle-bound/STATEMENT_FIDELITY.md"),
        "strawman": (S, "The bounty negates the formal bound, not a straw version of Collatz.", "bounty/CollatzRefutationChallenge.lean"),
        "falsifiability": (S, "A falsifier is an explicit short positive nontrivial cycle. The command that actually runs is the certificate replay, which is not that search.", "python3 -m humanlean falsify collatz-cycle-bound"),
        "falsification": (S, "Same named observation. The replay is the check we run.", "python3 -m humanlean falsify collatz-cycle-bound"),
        "proof_assistant_formalization": (S, "The bound is a Lean 4.35.0 proof. One kernel.", "lake build"),
        "lean4": (S, "Both the root and the vendor pin v4.35.0, commit eb6cafb as reported by lean --version.", "lean-toolchain"),
        "custom_axioms": (S, "Re-printed axioms of the headlines are only propext, Classical.choice, and Quot.sound.", "claims/collatz-cycle-bound/logs/axioms.txt"),
        "native_decide_extern": (S, "Banned-token scan over the vendor and the root.", "python3 -m humanlean check-banned"),
        "certificate_tampering": (S, "Manifest plus the tampered-mantissa theorem.", "python3 -m humanlean verify"),
        "broken_lemma": (S, "Dependencies are in the graph and in the build. No break is known.", "graph/argument_graph.json"),
        "lemma": (S, "Named lemmas are nodes.", "graph/argument_graph.json"),
        "lemma_collapse": (S, "Tainting the 2^18 lemma or the Farey lemma flags both cycle claims. Tainting Barina flags only the conditional claim.", "python3 -m humanlean blast source:barina-2025"),
        "fermat_numbers": (S, "The false inference in the lexicon is not a premise. The arithmetic erratum was checked.", "docs/source/ALEX_DISPROOF_LEXICON_ERRATUM.md"),
        "sic": (S, "The lexicon file is byte-for-byte. The correction sits beside it.", "docs/source/ALEX_DISPROOF_LEXICON_ERRATUM.md"),
        "emendation": (S, "We did not rewrite his sentence.", "docs/source/ALEX_DISPROOF_LEXICON.txt"),
    },
}


def _row(status, text, check=""):
    if status == S:
        return {"status": S, "evidence": text, "check": check}
    if status == NA:
        return {"status": NA, "reason": text}
    return {"status": O, "note": text}


def _default(claim, entry):
    fam = entry["family"]
    term = entry["term"]
    eid = entry["id"]
    if fam == "field":
        return _row(NA, f"{term} is a field named in the lexicon. This claim is not a result in that field.")
    if fam == "case_study":
        return _row(NA, f"{term} is a story in the lexicon, not a premise of this claim.")
    if fam == "barrier":
        if claim == "collatz-cycle-bound":
            return _row(NA, f"{term} does not apply to a Collatz cycle lower bound, and the claim does not say it sidesteps it.")
        return _row(NA, f"{term} is a barrier for other methods. This claim does not use that method.")
    if fam == "publishing":
        if claim != "collatz-cycle-bound":
            return _row(NA, f"{term} attaches to a published source. This claim cites none.")
        return _row(S, "Crossref relations are stored for the cited DOIs. Other editorial marks are refused by append-only history rather than asserted as events.", "claims/collatz-cycle-bound/history.jsonl")
    if fam == "archival":
        return _row(S, "History is append-only and the lexicon file is unedited.", "claims history.jsonl")
    if eid == "falsification":
        return _row(S, "The falsify command is the named test for this claim. A clean run is unrefuted on that test, not a guarantee.", "python3 -m humanlean falsify " + claim)
    if fam == "philosophy" and eid in {"anomaly", "paradigm_shift", "null_hypothesis", "type_i_error", "type_ii_error"}:
        return _row(NA, "This claim is not a statistical or experimental series.")
    if fam == "tool" and eid in {"coq", "isabelle", "agda", "sat_smt", "frontiermath"}:
        return _row(NA, f"{term} is not the checker used for this claim.")
    if fam == "tool" and eid in {"alphaevolve", "neuro_symbolic_search"} and claim != "collatz-cycle-bound":
        return _row(NA, "This closed kernel-checked statement was not searched by a model, and the proof does not need that search.")
    if fam == "tool" and eid in {"proof_assistant_formalization", "lean4"}:
        return _row(S, "The claim is formalized in Lean 4.35.0.", "lake build")
    if fam == "cs" and eid in {"deprecation", "hotfix", "patch", "undefined_behavior"}:
        return _row(NA, f"{term} is a software-lifecycle event. This claim is not in that state.")
    if fam == "cs" and eid == "fuzzing":
        return _row(O, "No fuzzer was run. Finite checks are enumerated ranges, not fuzz campaigns.")
    if fam == "cs" and eid == "regression":
        return _row(S, "Unit tests and lake build are the regression gate for this revision.", "python3 -m unittest tests/test_humanlean.py")
    if fam == "cs" and eid == "invariant" and claim != "collatz-cycle-bound":
        return _row(NA, "This claim is not a state machine with an invariant to break.")
    if fam == "checker" and eid in {"kernel_bug", "toolchain_tampering", "stamp_forgery"}:
        return _row(O, entry["defense"])
    if fam == "checker":
        return _row(S, entry["defense"], "python3 -m humanlean verify")
    if fam == "foundations" and eid == "inconsistency":
        return _row(O, entry["defense"])
    if fam == "foundations":
        return _row(NA, f"{term} is not a result claimed here.")
    if fam == "source" and eid == "agent_asserted_source" and claim != "collatz-cycle-bound":
        return _row(NA, "This claim cites no external source. Lexicon URLs are not premises of it.")
    if fam == "source" and eid == "misquoted_theorem" and claim != "collatz-cycle-bound":
        return _row(NA, "No external theorem is cited.")
    if fam == "computation":
        return _row(NA, "No separate numeric certificate of this kind is claimed beyond the Lean proof.")
    if fam in {"method", "object", "proof_flaw", "rhetoric", "status"}:
        return _row(NA, f"{term} is not the method or the object of this claim, and the write-up does not use it as one.")
    return None


def coverage_for(claim_id: str) -> dict:
    overrides = OVERRIDES.get(claim_id, {})
    out = {}
    for entry in ENTRIES:
        if entry["id"] in overrides:
            status, text, *rest = overrides[entry["id"]]
            check = rest[0] if rest else ""
            out[entry["id"]] = _row(status, text, check)
            continue
        default = _default(claim_id, entry)
        if default is None:
            # Applicable in principle, not closed by a specific artifact.
            out[entry["id"]] = _row(
                O,
                entry["defense"] + " No claim-specific artifact closes this class beyond that description.",
            )
        else:
            out[entry["id"]] = default
    return out


def open_items(claim_id: str) -> list[str]:
    return [i for i, row in coverage_for(claim_id).items() if row["status"] == "open"]


def emit(root):
    import json
    import re
    from pathlib import Path

    root = Path(root)
    ids = [e["id"] for e in ENTRIES]
    if len(ids) != len(set(ids)):
        raise SystemExit("duplicate taxonomy ids")
    (root / "attacks").mkdir(exist_ok=True)
    lexicon_path = root / "docs/source/ALEX_DISPROOF_LEXICON.txt"
    lexicon_bytes = lexicon_path.read_bytes()
    import hashlib
    source_sha256 = hashlib.sha256(lexicon_bytes).hexdigest()
    (root / "attacks/taxonomy.json").write_text(json.dumps({
        "version": "0.1.0",
        "source": "docs/source/ALEX_DISPROOF_LEXICON.txt",
        "source_sha256": source_sha256,
        "source_note": "SHA-256 of Alex's original file, byte-for-byte. The manifest line for this path is the authenticated source of the taxonomy. URLs inside the file are still agent-asserted.",
        "entries": ENTRIES,
    }, indent=2) + "\n")
    claims = ["arith-double", "comb-pigeon", "cond-checked", "collatz-cycle-bound"]
    lines = [
        "# Attack taxonomy",
        "",
        f"Source text: `docs/source/ALEX_DISPROOF_LEXICON.txt`, sha256 `{source_sha256}`, stored byte-for-byte. "
        "That hash is the manifest line for the file and the authenticated source of this taxonomy. "
        "URLs and historical sentences inside the file are agent-asserted until a record says otherwise. "
        "The 2^5+1 sentence is annotated in `docs/source/ALEX_DISPROOF_LEXICON_ERRATUM.md` and is not corrected inside his file.",
        "",
        "Threat model, his words: a hostile referee trying to destroy the claim. "
        "Each class is survived only with a named check, not applicable with a one-line reason, or open. "
        "Open is not failure of honesty. Unrefuted means no class is open, and it is still not a guarantee.",
        "",
        f"{len(ENTRIES)} entries. Machine-readable list: `attacks/taxonomy.json`. Per-claim status: `claims/<id>/taxonomy.json`.",
        "",
    ]
    for e in ENTRIES:
        lines.append(f"## {e['term']}")
        lines.append("")
        lines.append(f"Id `{e['id']}`, family `{e['family']}`.")
        if e["aliases"]:
            lines.append("Also called: " + ", ".join(e["aliases"]) + ".")
        lines.append("")
        lines.append(e["definition"])
        lines.append("")
        lines.append("How HumanLean treats it: " + e["defense"])
        lines.append("")
    (root / "docs").mkdir(exist_ok=True)
    (root / "docs/ATTACK_TAXONOMY.md").write_text("\n".join(lines) + "\n")
    for cid in claims:
        cov = coverage_for(cid)
        missing = [i for i in ids if i not in cov]
        if missing:
            raise SystemExit(f"{cid} missing {missing}")
        dest = root / "claims" / cid
        dest.mkdir(parents=True, exist_ok=True)
        (dest / "taxonomy.json").write_text(json.dumps({"claim_id": cid, "classes": cov}, indent=2) + "\n")
    lexicon = lexicon_bytes.decode()
    raw_urls = re.findall(r"https://[^\s>\]]+", lexicon)
    urls = []
    for url in raw_urls:
        while url.endswith(")") and url.count(")") > url.count("("):
            url = url[:-1]
        urls.append(url)
    urls = sorted(set(urls))
    (root / "docs/source/lexicon-urls.json").write_text(json.dumps({
        "status": "agent-asserted",
        "note": "Extracted from the lexicon. Not fetched for authentication.",
        "urls": urls,
    }, indent=2) + "\n")
    return {"entries": len(ENTRIES), "urls": len(urls), "open": {c: open_items(c) for c in claims}}

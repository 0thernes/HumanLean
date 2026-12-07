# Attack taxonomy

Source text: `docs/source/ALEX_DISPROOF_LEXICON.txt`, sha256 `2ecd7a3e3056f52cecef02bba8cdd8d6e96adac4824dd97f28541ddc8c68eda8`, stored byte-for-byte. That hash is the manifest line for the file and the authenticated source of this taxonomy. URLs and historical sentences inside the file are agent-asserted until a record says otherwise. The 2^5+1 sentence is annotated in `docs/source/ALEX_DISPROOF_LEXICON_ERRATUM.md` and is not corrected inside his file.

Threat model, his words: a hostile referee trying to destroy the claim. Each class is survived only with a named check, not applicable with a one-line reason, or open. Open is not failure of honesty. Unrefuted means no class is open, and it is still not a guarantee.

165 entries. Machine-readable list: `attacks/taxonomy.json`. Per-claim status: `claims/<id>/taxonomy.json`.

## Disproof

Id `disproof`, family `method`.

Showing a statement is false, or the evidence used to do so. In logic this is a proof of the negation.

How HumanLean treats it: HumanLean publishes the negation as a refutation bounty and does not treat an unproved negation as a result.

## Refutation

Id `refutation`, family `rhetoric`.

Completely showing an opposing argument is wrong. The lexicon also lists it as a synonym of disproof, stronger than a rebuttal.

How HumanLean treats it: A refutation of a HumanLean claim is a kernel-checked proof of the bounty statement, not a prose objection.

## Rebuttal

Id `rebuttal`, family `rhetoric`.

Evidence or argument offered to contradict a claim. The lexicon ranks it weaker than refutation.

How HumanLean treats it: Narrative ledger entries marked rebutted must name a Lean theorem. Prose alone is not a rebuttal.

## Counterevidence

Id `counterevidence`, family `rhetoric`.

Evidence offered against a claim, listed as a synonym of disproof.

How HumanLean treats it: Counterevidence against a formal claim has to be a counterexample, a broken lemma, or a failed check in the ledger.

## Falsification

Id `falsification`, family `philosophy`.

Showing a hypothesis or model is false by a named observation or test. Also a proof-status word in the lexicon.

How HumanLean treats it: Each claim names a falsifying observation and a command. A clean run is unrefuted on that command, not a guarantee.

## Confutation

Id `confutation`, family `rhetoric`.

Overwhelming an argument so thoroughly that it is silenced. A rhetorical grade of refutation, not a formal method.

How HumanLean treats it: HumanLean does not claim confutation. The formal bar is a proof of the negation or a failed check.

## Disproof by counterexample

Id `disproof_by_counterexample`, family `method`.

One object inside a universal claim's domain where the claim fails. The lexicon's example is that 2 is prime and even.

How HumanLean treats it: Universal claims are either kernel-checked for every element, or searched on a stated finite range.

## Counterexample

Id `counterexample`, family `object`.

The specific object that breaks a general rule.

How HumanLean treats it: The falsify command looks for one. A kernel proof is a certificate that none exists inside the stated domain.

## Disproof by contradiction

Id `disproof_by_contradiction`, family `method`.

Assume the claim and derive an impossibility such as 1 = 0.

How HumanLean treats it: Where a proof uses contradiction, the kernel checks the term. Prose reductios are not accepted as proofs.

## Reductio ad absurdum

Id `reductio_ad_absurdum`, family `method`.

The lexicon's Latin name for disproof by contradiction.

How HumanLean treats it: Same bar as disproof by contradiction: a kernel term, not a story.

## Proof by contradiction

Id `proof_by_contradiction`, family `method`.

The lexicon's name for showing a claim false by assuming it and reaching an impossibility.

How HumanLean treats it: Recorded separately from reductio so the name is not dropped. The check is the same kernel bar.

## Proof of negation

Id `proof_of_negation`, family `method`.

A direct proof of ¬P. The lexicon associates it especially with existence claims.

How HumanLean treats it: Adversarial modules prove negations of perturbed statements. The bounty is ¬P for the claim itself, left open.

## Disproof by contrapositive

Id `disproof_by_contrapositive`, family `method`.

For 'if P then Q', show Q can be false while P is true.

How HumanLean treats it: None of the certified statements is established by an unverified contrapositive reformulation.

## Fallacy

Id `fallacy`, family `proof_flaw`.

A flaw in reasoning that makes an argument invalid even if the conclusion happens to be true.

How HumanLean treats it: Statement-fidelity notes pair the English sentence with the formal type so a true-by-coincidence reading has to survive the type.

## Sophism

Id `sophism`, family `proof_flaw`.

The lexicon's pair-term for a hidden fallacy, with dividing by zero as the stock example.

How HumanLean treats it: Kept as its own entry. The check is the same fidelity and kernel bar as fallacy; dividing by zero is not a step we use.

## Conjecture

Id `conjecture`, family `status`.

An unproved statement suspected to be true, until a proof or a disproof.

How HumanLean treats it: The Collatz conjecture is labeled conjectured. The cycle bounds are not labeled as a proof of it.

## Pathological example

Id `pathological_example`, family `object`.

An object built to break a rule that ordinary examples survive.

How HumanLean treats it: Nearby monsters are separate tests: base 5 against the Collatz shape, and the swapped pigeon.

## Monster

Id `monster`, family `object`.

The lexicon's other name for a pathological example.

How HumanLean treats it: Separate entry. The Collatz monster test is the base-5 shape, not a claim that every monster was enumerated.

## Edge case

Id `edge_case`, family `object`.

An extreme input, such as 0, where a formula breaks.

How HumanLean treats it: Endpoints that appear in the statement are instantiated: n = 0, the bound 8, the trivial Collatz cycle.

## Corner case

Id `corner_case`, family `object`.

The lexicon's other name for an edge case, including infinity and the empty set.

How HumanLean treats it: Separate entry. Infinity and the empty set are N/A where the statement is about Nat or Fin.

## Vacuous truth

Id `vacuous_truth`, family `proof_flaw`.

A conditional that is true only because its hypothesis is impossible. The lexicon's picture is 'all unicorns are purple'.

How HumanLean treats it: Non-vacuity theorems show hypotheses that are satisfiable. An external hypothesis that is not witnessed stays open.

## Antinomy

Id `antinomy`, family `object`.

Two rules that contradict each other and expose a bad assumption. Russell's paradox is the lexicon's case.

How HumanLean treats it: No claim uses unrestricted comprehension. An antinomy in the cited sources would be a watch hit.

## Paradox

Id `paradox`, family `object`.

The lexicon's pair-term for antinomy: two valid-looking proofs that contradict.

How HumanLean treats it: Separate entry. The claims are single formal statements, not a pair of competing proofs.

## Lemma

Id `lemma`, family `proof_flaw`.

A smaller result used to prove a theorem.

How HumanLean treats it: Lemmas a claim rests on are nodes in the argument graph. lake build checks the ones in this repo.

## Theorem

Id `theorem`, family `proof_flaw`.

The main proved statement a lemma supports.

How HumanLean treats it: The comparator checks that the proved theorem is the challenged statement, not a nearby one.

## Corollary

Id `corollary`, family `proof_flaw`.

An easy consequence of a theorem. It falls if the theorem falls.

How HumanLean treats it: two_plus_two is a finite corollary of the doubling identity and is proved on its own, not assumed.

## Lemma/theorem/corollary collapse

Id `lemma_collapse`, family `proof_flaw`.

If a lemma is false, every theorem and corollary that uses it is unsupported.

How HumanLean treats it: Blast radius walks depends_on edges from a tainted lemma to the claims that rest on it.

## Non-sequitur

Id `non_sequitur`, family `proof_flaw`.

A step whose conclusion does not follow from the previous steps.

How HumanLean treats it: lake build is the check that the formal steps follow. It is one kernel, not an independent replay.

## Circular reasoning

Id `circular_reasoning`, family `proof_flaw`.

Using the claim as one of its own hypotheses.

How HumanLean treats it: Conditional claims name the hypothesis. The unconditional Collatz bound does not assume that every orbit reaches 1.

## Petitio principii

Id `petitio_principii`, family `proof_flaw`.

The lexicon's Latin name for circular reasoning.

How HumanLean treats it: Separate name, same check as circular reasoning.

## Countermodel

Id `countermodel`, family `method`.

A whole structure in which the axioms hold and the claimed theorem fails.

How HumanLean treats it: Where the domain is a concrete type, a countermodel is a concrete element. Nonstandard models are not claimed.

## Minimal counterexample

Id `minimal_counterexample`, family `method`.

A smallest or simplest counterexample. The lexicon ties it to proof by minimal counterexample.

How HumanLean treats it: Finite domains decide every element. The Collatz element lower bound is the minimality lemma the cycle theorem uses.

## Infinite descent

Id `infinite_descent`, family `method`.

The lexicon's name for the technique whose key step is a minimal counterexample.

How HumanLean treats it: Not used as a prose method. A dependency on a descent lemma is either kernel-checked or marked open if not reimplemented.

## Proof by minimal counterexample

Id `proof_by_minimal_counterexample`, family `method`.

Assume a counterexample, pass to a least one, and derive a contradiction.

How HumanLean treats it: Separate from the object 'minimal counterexample'. HumanLean does not accept this pattern unless the kernel checks it.

## Certificate of non-existence

Id `certificate_of_nonexistence`, family `method`.

Data that lets someone else check that no solution exists.

How HumanLean treats it: A kernel-checked proof of a universal claim is that certificate for its domain. Conditional claims say so.

## Refutation certificate

Id `refutation_certificate`, family `method`.

The lexicon's other name for a machine-checkable disproof.

How HumanLean treats it: The bounty is the slot where a refutation certificate would land. None is shipped.

## Unsatisfiability (UNSAT)

Id `unsatisfiability`, family `method`.

A set of constraints cannot hold simultaneously.

How HumanLean treats it: Finite Boolean claims are decided by the kernel. No DRAT or LRAT proof is produced.

## Inconsistency

Id `inconsistency`, family `foundations`.

A system proves both P and ¬P.

How HumanLean treats it: The axiom audit lists axioms. It does not prove Lean consistent.

## Non-constructive disproof

Id `nonconstructive_disproof`, family `method`.

A proof that a counterexample exists somewhere without exhibiting it.

How HumanLean treats it: The lexicon warns against witness-free disproofs. The bounty demands an existence proof the kernel can check; we do not supply a non-constructive disproof of Collatz.

## Degenerate case

Id `degenerate_case`, family `object`.

A limit where an object collapses, such as a triangle of area zero, and formulas break unless excluded.

How HumanLean treats it: Degenerate inputs that sit in the statement are hypotheses or tested endpoints, not silent omissions.

## Obstruction

Id `obstruction`, family `method`.

An algebraic or topological quantity whose being nonzero rules a construction out.

How HumanLean treats it: The Collatz obstruction is the Farey inequality. Toy claims do not use an obstruction.

## Blow-up

Id `blow_up`, family `method`.

A solution becoming infinite in finite time, used as a disproof of global smoothness.

How HumanLean treats it: None of these statements is a PDE existence theorem.

## Singularity

Id `singularity`, family `method`.

The lexicon's pair-term for blow-up.

How HumanLean treats it: Separate entry. No division by zero and no singular limit is in the certified statements.

## No-go theorem

Id `no_go_theorem`, family `method`.

A theorem that an entire desired situation is impossible. The lexicon names Bell and Arrow.

How HumanLean treats it: HumanLean states no no-go theorem. Bell and Arrow are not results of this repo.

## Impossibility proof

Id `impossibility_proof`, family `method`.

A proof that a construction cannot be done under the stated rules, such as angle trisection by compass and straightedge.

How HumanLean treats it: The cycle bounds are lower bounds, not an impossibility proof of a nontrivial cycle, and not a proof of Collatz.

## Resolution refutation

Id `resolution_refutation`, family `method`.

A clause proof that ends in the empty clause.

How HumanLean treats it: Not produced. Finite checks are decide +kernel. A DRAT/LRAT pipeline is a roadmap item, not a result.

## Falsifying assignment

Id `falsifying_assignment`, family `method`.

A truth assignment that makes a Boolean formula false.

How HumanLean treats it: Perturbed Boolean statements are decided false: 2+2=5, the pigeon conjunction, a tampered Collatz mantissa.

## Counter-assignment

Id `counter_assignment`, family `method`.

The lexicon's other name for a falsifying assignment.

How HumanLean treats it: Separate entry, same decided examples.

## Forcing

Id `forcing`, family `foundations`.

Cohen's method of building a model where a statement fails, used to show unprovability from the axioms.

How HumanLean treats it: No forcing argument is claimed, and none of these statements is an independence result.

## Invariant obstruction

Id `invariant_obstruction`, family `method`.

An invariant whose value rules a deformation or construction out.

How HumanLean treats it: The Farey pair is the Collatz invariant obstruction. It is not a characteristic class.

## Characteristic class

Id `characteristic_class`, family `method`.

The lexicon's topological fingerprint: different fingerprints mean one space does not deform into the other.

How HumanLean treats it: No topological classification is claimed.

## Infeasibility certificate

Id `infeasibility_certificate`, family `method`.

A certificate that a constraint system has no solution.

How HumanLean treats it: No linear program is solved here.

## Farkas' lemma

Id `farkas_lemma`, family `method`.

The lexicon's named source of infeasibility certificates for linear inequalities.

How HumanLean treats it: Separate from the generic certificate. Farkas is not invoked.

## Discrepancy

Id `discrepancy`, family `object`.

A measured failure of an object to meet an ideal pattern. Nonzero discrepancy disproves perfection.

How HumanLean treats it: No discrepancy bound is claimed.

## Defect

Id `defect`, family `object`.

The lexicon's pair-term for discrepancy.

How HumanLean treats it: Separate entry. No defect statistic is claimed.

## Refutation tree

Id `refutation_tree`, family `method`.

A branching case tree that is a disproof when every branch closes.

How HumanLean treats it: Not constructed. The pigeon proof is a finite case split checked by decide, not a tableau export.

## Semantic tableau

Id `semantic_tableau`, family `method`.

The lexicon's other name for a refutation tree.

How HumanLean treats it: Separate entry. No tableau is exported.

## Witness to a negation

Id `witness_to_negation`, family `method`.

A concrete object plus a proof that the predicate fails there. The constructive way to refute a universal claim.

How HumanLean treats it: Perturbed universals have witnesses: n = 1 for tripling, the always-false checker, distinct Fin values.

## Inhabitation of the bottom type

Id `inhabitation_of_bottom`, family `method`.

In Lean, Coq, or Agda, a term of P → False is a disproof of P.

How HumanLean treats it: Adversarial theorems are such terms for the perturbed statements. The bounty asks for one for the claim itself and does not contain it.

## Bottom type (⊥)

Id `bottom_type`, family `method`.

The empty type the lexicon calls Bottom, used as falsum in type-theoretic proof assistants.

How HumanLean treats it: Separate entry so ⊥ is not folded into the inhabitation method. Lean's False is the type we use.

## Negative result

Id `negative_result`, family `status`.

A proof that a sought pattern or algorithm does not exist.

How HumanLean treats it: The cycle bounds are negative only about short cycles. They are not a negative result on Collatz itself.

## Falsum

Id `falsum`, family `method`.

The lexicon's name for a statement false under every interpretation, the end of a classical contradiction.

How HumanLean treats it: We do not derive an unconditional falsum. sorryAx is rejected so a fake falsum cannot hide in a hole.

## Contradictory proposition

Id `contradictory_proposition`, family `object`.

One of a pair of statements whose truth values are opposites.

How HumanLean treats it: The bounty is the contradictory of the claim. It is stated and unproved.

## Antilogous proposition

Id `antilogous_proposition`, family `object`.

The lexicon's classical name for the other side of a contradictory pair.

How HumanLean treats it: Separate entry. Same bounty.

## Counter-instance

Id `counter_instance`, family `object`.

An older name for a counterexample to a universally quantified predicate.

How HumanLean treats it: Separate entry. Same search and kernel bar as counterexample.

## Undecidable statement

Id `undecidable_statement`, family `foundations`.

A statement the lexicon says cannot be proved or refuted from the stated rules.

How HumanLean treats it: No undecidability theorem is claimed. Collatz is not labeled undecidable.

## Independent statement

Id `independent_statement`, family `foundations`.

The lexicon's example is the Continuum Hypothesis: true in some models, false in others.

How HumanLean treats it: No independence from ZFC or from Lean's axioms is claimed.

## Continuum hypothesis

Id `continuum_hypothesis`, family `case_study`.

The lexicon's example of an independent statement.

How HumanLean treats it: Not a claim of this repository.

## Barrier theorem

Id `barrier_theorem`, family `barrier`.

A result that a family of proof methods cannot solve a problem.

How HumanLean treats it: No barrier theorem is formalized here. Hard-problem claims must say which barriers they do not cross.

## Relativization barrier

Id `relativization_barrier`, family `barrier`.

Baker–Gill–Solovay: diagonalization relativizes, and oracles exist on both sides of P versus NP, so diagonalization will not settle it.

How HumanLean treats it: These claims do not use diagonalization and do not claim to separate P from NP.

## Natural proofs barrier

Id `natural_proofs_barrier`, family `barrier`.

Razborov–Rudich: natural combinatorial proofs of circuit lower bounds would break one-way functions.

How HumanLean treats it: No circuit lower bound is claimed.

## Algebrization barrier

Id `algebrization_barrier`, family `barrier`.

Aaronson–Wigderson: arithmetization does not by itself escape the relativization barrier for P versus NP.

How HumanLean treats it: No arithmetization of a complexity class is claimed.

## Conditional lower bound

Id `conditional_lower_bound`, family `barrier`.

A theorem of the form 'a fast algorithm for X would refute a named hypothesis'.

How HumanLean treats it: The Barina bound is conditional on hver, which is a verification hypothesis, not SETH. It is labeled conditional.

## SETH-hardness

Id `seth`, family `barrier`.

The lexicon's example of a conditional lower bound from the Strong Exponential Time Hypothesis.

How HumanLean treats it: SETH is not assumed and not concluded.

## Neuro-symbolic counterexample search

Id `neuro_symbolic_search`, family `tool`.

The lexicon's picture of an LLM proposing patterns and a SAT or SMT solver checking them, including against Erdős problems.

How HumanLean treats it: Not run. A kernel proof is not a substitute search log, and a missing search is recorded as open where a search could still matter.

## Proof-assistant formalization

Id `proof_assistant_formalization`, family `tool`.

Translating a proof into Lean, Coq, or Isabelle so a kernel can find a hidden gap.

How HumanLean treats it: The certified claims are Lean 4 formalizations on v4.35.0. That is the defense, not an independent second kernel.

## Lean 4

Id `lean4`, family `tool`.

The proof assistant named in the lexicon and pinned in this repository.

How HumanLean treats it: lean-toolchain is leanprover/lean4:v4.35.0. lake build runs that kernel.

## Coq

Id `coq`, family `tool`.

A proof assistant the lexicon names beside Lean.

How HumanLean treats it: Not used. A Coq check is not claimed.

## Isabelle

Id `isabelle`, family `tool`.

A proof assistant the lexicon names beside Lean.

How HumanLean treats it: Not used.

## Agda

Id `agda`, family `tool`.

Named in the lexicon next to bottom-type inhabitation.

How HumanLean treats it: Not used.

## AlphaEvolve / RL refutation

Id `alphaevolve`, family `tool`.

The lexicon's name for training a searcher that is rewarded for pushing a construction toward breaking a bound.

How HumanLean treats it: Not run.

## SAT/SMT solver

Id `sat_smt`, family `tool`.

The checking half of the lexicon's neuro-symbolic picture.

How HumanLean treats it: Not run. decide +kernel is not a SAT solver and does not emit DRAT.

## Epoch AI FrontierMath

Id `frontiermath`, family `tool`.

A benchmark the lexicon cites for frontier automated disproof. The citation URLs are not API-verified here.

How HumanLean treats it: Not used, and not a dependency of any claim.

## Blow-up criteria

Id `blow_up_criteria`, family `method`.

The lexicon's Navier–Stokes weapon: a finite-time blow-up would refute global smoothness.

How HumanLean treats it: Not a fluid-dynamics claim.

## Zero-free region

Id `zero_free_region`, family `method`.

A region of the complex plane with no zeta zeros. The lexicon ties it to attacks on the Riemann hypothesis.

How HumanLean treats it: Not an analytic-number-theory claim.

## Off-line zero

Id `off_line_zero`, family `object`.

A nontrivial zeta zero whose real part is not 1/2. One such zero would disprove the Riemann hypothesis.

How HumanLean treats it: Not claimed, and no zero was computed.

## Independence (ZFC)

Id `independence_zfc`, family `foundations`.

Unprovability and unrefutability from the Zermelo–Fraenkel axioms with choice.

How HumanLean treats it: Not claimed. The Lean axiom audit is not a ZFC independence proof.

## Minimal criminal

Id `minimal_criminal`, family `method`.

The lexicon's graph-theory name for a least counterexample, associated with the Four Color Theorem.

How HumanLean treats it: Not the method of these proofs. The Collatz element bound is a different lemma and is named as such.

## Minimal counterexample induction

Id `minimal_counterexample_induction`, family `method`.

Assume a least failure and derive that it cannot be least.

How HumanLean treats it: Not the written method of the toy proofs. Not claimed as a formalized scheme for Collatz.

## Proof theory and metamathematics

Id `proof_theory`, family `field`.

The lexicon's name for mathematics about proofs: how strong a disproof has to be, and what is unsolvable.

How HumanLean treats it: This repository is a certificate system, not a contribution to proof theory.

## Metamathematics

Id `metamathematics`, family `field`.

Listed with proof theory in the lexicon. Kept separate so the name is not dropped.

How HumanLean treats it: No metamathematical completeness or ordinal analysis is claimed.

## Reverse mathematics

Id `reverse_mathematics`, family `field`.

Starting from a theorem and finding the weakest axioms that prove it.

How HumanLean treats it: The hypothesis table records which named hypotheses are used. It is not a reverse-mathematics calibration.

## Computability theory

Id `computability_theory`, family `field`.

The lexicon's field for what is solvable at all.

How HumanLean treats it: No computability classification of Collatz is claimed.

## Complexity theory

Id `complexity_theory`, family `field`.

The lexicon's field for barriers and speed limits of algorithms.

How HumanLean treats it: No complexity separation is claimed.

## Automated reasoning and formal verification

Id `automated_reasoning`, family `field`.

The lexicon's field for Lean and SAT solvers used to hunt counterexamples and gaps.

How HumanLean treats it: HumanLean is a small piece of that practice. It does not claim a new automated-reasoning theorem.

## Russell's paradox

Id `russell_paradox`, family `case_study`.

The lexicon's 1901 counterexample to Frege's comprehension: the set of sets that do not contain themselves.

How HumanLean treats it: Not an attack on these statements. It is why the checker-trust and foundation entries stay honest about what we did not prove.

## Barber paradox

Id `barber_paradox`, family `case_study`.

The lexicon's telling of Russell's paradox: a barber who shaves exactly those who do not shave themselves.

How HumanLean treats it: Illustration only. Not a claim.

## Frege's Basic Laws

Id `frege_basic_laws`, family `case_study`.

The lexicon's account of Frege receiving Russell's letter as volume 2 went to press, and the appendix on a shaken foundation.

How HumanLean treats it: The quoted appendix sentence is agent-asserted from the lexicon, not checked against a critical edition.

## Foundational crisis

Id `foundational_crisis`, family `case_study`.

The lexicon's name for the aftermath: naive comprehension replaced by ZFC.

How HumanLean treats it: Historical frame. These claims are not a foundation.

## ZFC

Id `zfc`, family `foundations`.

Zermelo–Fraenkel set theory with choice, which the lexicon presents as the repair for naive comprehension.

How HumanLean treats it: Lean's kernel is not identified with a particular ZFC formalization here.

## Gödel's incompleteness theorems

Id `goedel_incompleteness`, family `case_study`.

The lexicon's 1931 theorems, described there as showing mathematics cannot be complete in the stated sense. That description is agent-asserted.

How HumanLean treats it: Not a result of this repository, and not a license to call Collatz undecidable.

## Fermat numbers

Id `fermat_numbers`, family `case_study`.

The lexicon says 2^5+1 = 33 is composite and thereby disproves Fermat's conjecture on 2^(2^n)+1. That inference is wrong. See the erratum file.

How HumanLean treats it: The arithmetic of 33 and of F5 = 641 × 6700417 is checked. The historical sentence is not used as a premise of any claim.

## Bell's theorem

Id `bell_theorem`, family `case_study`.

The lexicon's example of a no-go theorem.

How HumanLean treats it: Not proved here and not a dependency.

## Arrow's impossibility theorem

Id `arrow_theorem`, family `case_study`.

The lexicon's other example of a no-go theorem.

How HumanLean treats it: Not proved here and not a dependency.

## Angle trisection

Id `angle_trisection`, family `case_study`.

The lexicon's example of an impossibility proof: trisecting an arbitrary angle with compass and straightedge.

How HumanLean treats it: Not a claim.

## Four Color Theorem

Id `four_color`, family `case_study`.

The lexicon's home for the phrase minimal criminal.

How HumanLean treats it: Not a claim, and not the method of the cycle bound.

## Baker–Gill–Solovay

Id `baker_gill_solovay`, family `case_study`.

The lexicon's citation for the relativization barrier. The URLs are not API-verified.

How HumanLean treats it: Named so the barrier entry has a source. Not a dependency.

## Razborov–Rudich

Id `razborov_rudich`, family `case_study`.

The lexicon's citation for natural proofs.

How HumanLean treats it: Not a dependency.

## Aaronson–Wigderson

Id `aaronson_wigderson`, family `case_study`.

The lexicon's citation for algebrization.

How HumanLean treats it: Not a dependency.

## Erdős problems

Id `erdos_problems`, family `case_study`.

The lexicon's example target of neuro-symbolic counterexample search.

How HumanLean treats it: Not attacked here.

## Navier–Stokes

Id `navier_stokes`, family `case_study`.

The lexicon's example of a blow-up criterion.

How HumanLean treats it: Not a claim.

## Riemann hypothesis

Id `riemann_hypothesis`, family `case_study`.

The lexicon's example of an off-line zero as a one-point disproof.

How HumanLean treats it: Not a claim.

## P versus NP

Id `p_vs_np`, family `case_study`.

The lexicon's running example for barrier theorems.

How HumanLean treats it: Not a claim.

## Erratum

Id `erratum`, family `publishing`.

A publisher or printer correction that does not change the mathematics. Plural errata. Not a disproof.

How HumanLean treats it: Crossref update and relation fields are watched. A fatal logic error is not to be laundered as an erratum.

## Errata

Id `errata`, family `publishing`.

The plural the lexicon pairs with erratum.

How HumanLean treats it: Separate entry. Same watch.

## Corrigendum

Id `corrigendum`, family `publishing`.

An author correction that does not ruin the main conclusion. Plural corrigenda.

How HumanLean treats it: Watched via Crossref. A disproof of a main theorem is a retraction, not a corrigendum.

## Corrigenda

Id `corrigenda`, family `publishing`.

The plural.

How HumanLean treats it: Separate entry. Same watch.

## Addendum

Id `addendum`, family `publishing`.

Material added after publication that is not an error fix. Plural addenda.

How HumanLean treats it: Watched. An addendum that changes a used statement is a blast-radius event.

## Addenda

Id `addenda`, family `publishing`.

The plural.

How HumanLean treats it: Separate entry. Same watch.

## Expression of concern

Id `expression_of_concern`, family `publishing`.

An editor's warning that a paper is under investigation.

How HumanLean treats it: Watched via Crossref relations. Absence in one snapshot is not a permanent clean bill.

## Retraction

Id `retraction`, family `publishing`.

Withdrawal of a paper because a fatal flaw or a disproof destroyed the main result.

How HumanLean treats it: Watched. An accepted narrative attack downgrades the claim instead of being answered with an erratum.

## Emendation

Id `emendation`, family `publishing`.

A scholarly restoration of what an author is thought to have meant in a corrupted text.

How HumanLean treats it: We do not emend the lexicon. The 2^5+1 mistake is annotated beside it.

## Sic

Id `sic`, family `publishing`.

A mark that a peculiarity was in the quoted source.

How HumanLean treats it: The lexicon is quoted byte-for-byte. The erratum file is the sic, outside his text.

## Stet

Id `stet`, family `publishing`.

An instruction to let a challenged reading stand.

How HumanLean treats it: Nothing in a claim history is stetted by deletion. Corrections are appended.

## Dele

Id `dele`, family `publishing`.

A proofreader's delete mark.

How HumanLean treats it: Claim history is append-only. Records are not deleted.

## Rectification

Id `rectification`, family `publishing`.

A formal correction of a record so it matches the intent.

How HumanLean treats it: A rectification of a certificate is a new stamped history record, not a silent rewrite.

## Exoneration

Id `exoneration`, family `rhetoric`.

Clearing a theory after a failed disproof.

How HumanLean treats it: Surviving a listed check is not exoneration. The status word is unrefuted, and it is not a guarantee.

## Vindication

Id `vindication`, family `rhetoric`.

The lexicon's pair-term for exoneration.

How HumanLean treats it: Separate entry. Same refusal to upgrade a survived check into vindication.

## Fuzzing

Id `fuzzing`, family `cs`.

Throwing malformed inputs at a program to hunt a counterexample.

How HumanLean treats it: No fuzzer was run. Finite searches are enumerated ranges, not fuzz campaigns.

## Regression

Id `regression`, family `cs`.

A previously working check that breaks after a change.

How HumanLean treats it: Unit tests and lake build are the regression gate for this revision.

## Deprecation

Id `deprecation`, family `cs`.

Marking a feature unsafe to rely on. The lexicon calls it a soft retraction.

How HumanLean treats it: No certified claim is deprecated. A future deprecation has to be an appended history record.

## Hotfix

Id `hotfix`, family `cs`.

A rapid fix to a live flaw. The lexicon compares it to a corrigendum.

How HumanLean treats it: No hotfix is claimed. A repair would be a new commit and a new certificate, with the old one left in history.

## Patch

Id `patch`, family `cs`.

The lexicon's pair-term for hotfix.

How HumanLean treats it: Separate entry. Same rule.

## Invariant

Id `invariant`, family `cs`.

A condition that must hold in every state. A state where it fails disproves the algorithm.

How HumanLean treats it: The Collatz Farey inequality is the invariant that is checked. Toy claims are equations, not state machines.

## Undefined behavior

Id `undefined_behavior`, family `cs`.

An input, such as division by zero, on which the language makes no promise.

How HumanLean treats it: The certified statements do not divide. Nat and Int operations used here are defined.

## Falsifiability

Id `falsifiability`, family `philosophy`.

Popper's requirement: a claim is scientific only if some observation could refute it. The attribution is agent-asserted.

How HumanLean treats it: Every claim names the observation and the command. That is the falsifiability record.

## Anomaly

Id `anomaly`, family `philosophy`.

An observation that does not fit the current theory.

How HumanLean treats it: These claims are not experimental series. An anomalous cycle would be a counterexample, which is a different entry.

## Paradigm shift

Id `paradigm_shift`, family `philosophy`.

The lexicon's name for discarding a worldview after enough anomalies.

How HumanLean treats it: Not claimed.

## Null hypothesis

Id `null_hypothesis`, family `philosophy`.

The default 'nothing special' assumption a statistical test tries to reject.

How HumanLean treats it: No statistical test is claimed.

## Type I error

Id `type_i_error`, family `philosophy`.

Rejecting a true null: a false positive.

How HumanLean treats it: No statistical test is claimed, so no Type I rate is stated.

## Type II error

Id `type_ii_error`, family `philosophy`.

Failing to reject a false null: a false negative.

How HumanLean treats it: No statistical test is claimed, so no power is stated.

## Palimpsest

Id `palimpsest`, family `archival`.

A manuscript scraped and overwritten.

How HumanLean treats it: History is append-only so a claim is not overwritten.

## Expurgation

Id `expurgation`, family `archival`.

Cutting passages out before republication.

How HumanLean treats it: The lexicon is not expurgated. Claim records are not trimmed.

## Bowdlerization

Id `bowdlerization`, family `archival`.

Editing a text to remove what an editor finds improper. The lexicon names Thomas Bowdler. That attribution is agent-asserted.

How HumanLean treats it: Not done to the lexicon or to the formal statements.

## Novation

Id `novation`, family `archival`.

Replacing a flawed contract with a new valid one.

How HumanLean treats it: A revised claim is a new record that points at the old one, not a silent replacement.

## Repudiation

Id `repudiation`, family `archival`.

Rejecting the authority of a claim outright.

How HumanLean treats it: An accepted attack repudiates the affected scope and downgrades the honesty label.

## Retractation

Id `retractation`, family `archival`.

The lexicon's older word for retraction, tied to Augustine reviewing his own writings. The historical claim is agent-asserted.

How HumanLean treats it: Separate from journal retraction. A self-correction is an appended history record.

## Kernel soundness bug

Id `kernel_bug`, family `checker`.

A checker that accepts a false proof. lean4#14576, fixed in stable v4.32.2, is the recorded case. The nightly 4.34.0-2026-07-27 was vulnerable despite the higher version number.

How HumanLean treats it: The pin is v4.35.0. Pre-fix stables and pre-fix nightlies are refused. No second kernel was run, so this stays open.

## native_decide / extern / implemented_by

Id `native_decide_extern`, family `checker`.

Reductions that leave the kernel's checked fragment or add a trusted foreign implementation.

How HumanLean treats it: A comment-stripped scan fails the build's companion check if these tokens appear outside comments.

## Custom axioms

Id `custom_axioms`, family `checker`.

sorryAx, Lean.ofReduceBool, or any axiom outside propext, Classical.choice, and Quot.sound.

How HumanLean treats it: VerifyAxioms.lean locks #print axioms with #guard_msgs. The Collatz headlines were re-printed on v4.35.0.

## Toolchain tampering

Id `toolchain_tampering`, family `checker`.

A changed lean-toolchain file or a replaced compiler binary.

How HumanLean treats it: The toolchain file is hashed. The binary image is not pinned to a published tarball hash, so this stays open.

## Certificate tampering

Id `certificate_tampering`, family `checker`.

Editing a statement, a mantissa, or a certificate after the hash was taken.

How HumanLean treats it: The verifier recomputes the manifest. A tampered Collatz mantissa is a theorem that the checker returns false.

## Timestamp forgery

Id `stamp_forgery`, family `checker`.

An OpenTimestamps proof or an RFC 3161 token that does not cover this manifest.

How HumanLean treats it: Verification checks the digest inside the stamp. A missing stamp is pending, not a pass. Forgery that mismatches is a failure.

## Numeric certificate error

Id `numeric_certificate`, family `computation`.

A wrong mantissa, exponent, or Farey pair.

How HumanLean treats it: Python recomputes the four Collatz anchors and the exact 2^18 powers.

## Overflow and off-by-one

Id `overflow_off_by_one`, family `computation`.

A strictness bug or a fixed-width wrap.

How HumanLean treats it: Lean Nat is unbounded. The Collatz L = 2^18+1 identity is a theorem, and the 971 window is shown tight.

## Second-language disagreement

Id `replay_disagreement`, family `computation`.

An independent recomputation that does not match the certificate.

How HumanLean treats it: The replay must match. Disagreement fails verification.

## Search-range gap

Id `search_range_gap`, family `computation`.

A finite check that skips an endpoint, a residue, or a block.

How HumanLean treats it: Toy searches state their ranges. The Collatz 2^18 descent was not reimplemented in Python, so that dependency stays open.

## Misquoted theorem number

Id `misquoted_theorem`, family `source`.

Citing a numbered theorem the source does not contain.

How HumanLean treats it: 971 and the Barina-scale bounds are attributed to the Lean theorems and the replay, not to a numbered theorem of Eliahou or Barina.

## Agent-asserted source

Id `agent_asserted_source`, family `source`.

An identification of a paper or a theorem that an agent wrote and an API did not confirm.

How HumanLean treats it: Lexicon URLs and the Euler-1732 attribution are agent-asserted. The match from Barina's abstract to the exact hypothesis hver is open.

## Statement fidelity

Id `statement_fidelity`, family `proof_flaw`.

The formal statement is not the English sentence a reader thinks was proved.

How HumanLean treats it: Each claim has a fidelity note. The comparator checks Challenge and Solution types agree.

## Hidden or redundant hypothesis

Id `hidden_hypothesis`, family `proof_flaw`.

A hypothesis the prose omits, or one the conclusion does not need.

How HumanLean treats it: Named hypotheses are in the type. Dropping hver on the toy conditional claim is false. Redundancy of Collatz hver is not proved.

## Broken lemma

Id `broken_lemma`, family `proof_flaw`.

A cited lemma is false, retracted, or not the lemma the proof uses.

How HumanLean treats it: Blast radius plus lake build. No known break. A future erratum propagates.

## Strawman

Id `strawman`, family `rhetoric`.

Refuting a weaker or different claim than the one stated.

How HumanLean treats it: The bounty is the negation of the formal statement, not of a caricature. The fidelity note is the check.

## Debunking

Id `debunking`, family `rhetoric`.

Exposing a popular claim as overstated.

How HumanLean treats it: Calling the cycle bound a proof of Collatz would be the overstatement. The claim text forbids that upgrade.

## Impeachment of a source

Id `impeachment`, family `rhetoric`.

Showing a witness or a citation is unreliable.

How HumanLean treats it: Agent-asserted identifications are already impeached to the status open. API-checked bibliographic records are not treated as full-text verification.


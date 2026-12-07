module

public import PalomarSolution
public import NonVacuity
public import Adversarial
public import HumanLean.ToolchainPin

/-!
Axiom audit. Each `#guard_msgs` block fails elaboration unless `#print axioms`
reports no axioms, or only a subset of `propext`, `Classical.choice`, `Quot.sound`.
`sorryAx` and `Lean.ofReduceBool` are not on that list.
-/

/-- info: 'HumanLean.Challenge.double_add' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in #print axioms HumanLean.Challenge.double_add

/-- info: 'HumanLean.Challenge.two_plus_two' does not depend on any axioms -/
#guard_msgs in #print axioms HumanLean.Challenge.two_plus_two

/-- info: 'HumanLean.Challenge.pigeon' does not depend on any axioms -/
#guard_msgs in #print axioms HumanLean.Challenge.pigeon

/-- info: 'HumanLean.Challenge.pigeon_fun' depends on axioms: [propext] -/
#guard_msgs in #print axioms HumanLean.Challenge.pigeon_fun

/-- info: 'HumanLean.Challenge.at_bound' does not depend on any axioms -/
#guard_msgs in #print axioms HumanLean.Challenge.at_bound

/-- info: 'HumanLean.NonVacuity.nv_double' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in #print axioms HumanLean.NonVacuity.nv_double

/-- info: 'HumanLean.NonVacuity.nv_two_plus_two' does not depend on any axioms -/
#guard_msgs in #print axioms HumanLean.NonVacuity.nv_two_plus_two

/-- info: 'HumanLean.NonVacuity.nv_pigeon' depends on axioms: [propext] -/
#guard_msgs in #print axioms HumanLean.NonVacuity.nv_pigeon

/-- info: 'HumanLean.NonVacuity.nv_checked' does not depend on any axioms -/
#guard_msgs in #print axioms HumanLean.NonVacuity.nv_checked

/-- info: 'HumanLean.Adversarial.not_two_plus_two_eq_five' does not depend on any axioms -/
#guard_msgs in #print axioms HumanLean.Adversarial.not_two_plus_two_eq_five

/-- info: 'HumanLean.Adversarial.not_double_eq_triple' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in #print axioms HumanLean.Adversarial.not_double_eq_triple

/-- info: 'HumanLean.Adversarial.not_pigeon_conjunction' does not depend on any axioms -/
#guard_msgs in #print axioms HumanLean.Adversarial.not_pigeon_conjunction

/-- info: 'HumanLean.Adversarial.not_swapped_pigeon' does not depend on any axioms -/
#guard_msgs in #print axioms HumanLean.Adversarial.not_swapped_pigeon

/-- info: 'HumanLean.Adversarial.adv_drop_hver' does not depend on any axioms -/
#guard_msgs in #print axioms HumanLean.Adversarial.adv_drop_hver

/-- info: 'HumanLean.Adversarial.tampered_sum_rejected' does not depend on any axioms -/
#guard_msgs in #print axioms HumanLean.Adversarial.tampered_sum_rejected

/-- info: 'HumanLean.Adversarial.cert_shape_fails_for_five' does not depend on any axioms -/
#guard_msgs in #print axioms HumanLean.Adversarial.cert_shape_fails_for_five

/-- info: 'HumanLean.Adversarial.successor_2pow18' does not depend on any axioms -/
#guard_msgs in #print axioms HumanLean.Adversarial.successor_2pow18

/-- info: 'HumanLean.ToolchainPin.pin_after_14576' does not depend on any axioms -/
#guard_msgs in #print axioms HumanLean.ToolchainPin.pin_after_14576

/-- info: 'HumanLean.ToolchainPin.refuse_4_32_1' does not depend on any axioms -/
#guard_msgs in #print axioms HumanLean.ToolchainPin.refuse_4_32_1

/-- info: 'HumanLean.ToolchainPin.refuse_4_32_0' does not depend on any axioms -/
#guard_msgs in #print axioms HumanLean.ToolchainPin.refuse_4_32_0

/-- info: 'HumanLean.ToolchainPin.refuse_4_31_0' does not depend on any axioms -/
#guard_msgs in #print axioms HumanLean.ToolchainPin.refuse_4_31_0

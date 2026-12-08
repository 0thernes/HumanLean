module

import HumanLean.Arithmetic

/-! Input for `tools/minimize.sh`. The `#guard_msgs` block is the invariant; everything
else is noise. (lean-minimizer at 93bad500 inlines the import and drops `module`;
it kept these three declarations in our test, so read its output as self-contained,
not minimal.) -/

def unusedOne : Nat := 1
def unusedTwo : Nat := unusedOne + 1
theorem unusedLemma : unusedTwo = 2 := rfl

/-- info: 'HumanLean.Arithmetic.double_add' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms HumanLean.Arithmetic.double_add

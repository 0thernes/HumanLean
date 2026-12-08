import OMAStatements.S_demo_item

-- sorry admit native_decide axiom foo unsafe
/-
@[implemented_by Nat.add]
set_option debug.skipKernelTC true
set_option autoImplicit true
-/

def decoy : String := "sorry admit native_decide axiom unsafe"

theorem OMA.solution : type_of% @OMA.S_demo_item.main := by
  trivial

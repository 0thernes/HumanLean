module

-- public import <SubstantiveLibrary.Module>

/-!
# Solution

Restates `Replay.headline` with the same name and type and proves it from the
pinned substantive library, by definitional equality where possible.
-/

namespace Replay

public theorem headline : ∀ n : Nat, n + 0 = n := fun _ => rfl
-- In a real wrapper: `:= SubstantiveLibrary.theorem_name`

end Replay

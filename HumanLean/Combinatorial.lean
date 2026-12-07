module

namespace HumanLean.Combinatorial

/-- Pigeonhole, encoded so the finite fact is a kernel `decide`.
Three values in a two-element type cannot be pairwise distinct. -/
public theorem pigeon : ∀ a b c : Fin 2, a = b ∨ a = c ∨ b = c := by
  decide +kernel

/-- Any function `Fin 3 → Fin 2` takes the same value twice.
The collision of the three values is `pigeon`; the rest is unpacking. -/
public theorem pigeon_fun (f : Fin 3 → Fin 2) : ∃ i j : Fin 3, i ≠ j ∧ f i = f j := by
  have h : f 0 = f 1 ∨ f 0 = f 2 ∨ f 1 = f 2 := pigeon (f 0) (f 1) (f 2)
  rcases h with h | h | h
  · exact ⟨0, 1, by decide, h⟩
  · exact ⟨0, 2, by decide, h⟩
  · exact ⟨1, 2, by decide, h⟩

end HumanLean.Combinatorial

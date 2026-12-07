namespace FormalAtlas

/-!
Statement of record for the two headline cycle bounds.
This file is the Challenge side of the structural comparator.
It is not a second development, and it is not built on its own:
the types `iter`, `T`, and `oddCount` live in the vendored atlas.
The Solution is `FormalAtlas/CollatzContFrac.lean`.
-/

theorem collatz_nontrivial_cycle_odd_steps_ge_971_cf (d : Nat) (x : Int) (hd : 1 ≤ d) (hx : 0 < x) (hcyc : iter T d x = x) (h1 : x ≠ 1) (h2 : x ≠ 2) : 971 ≤ oddCount T d x ∧ 1539 ≤ d := sorry

theorem collatz_nontrivial_cycle_odd_steps_ge_of_barina (hver : ∀ n : Int, 1 ≤ n → n ≤ 2 ^ 71 → ∃ k : Nat, iter T k n = 1) (d : Nat) (x : Int) (hd : 1 ≤ d) (hx : 0 < x) (hcyc : iter T d x = x) (h1 : x ≠ 1) (h2 : x ≠ 2) : 72057431991 ≤ oddCount T d x ∧ 114208327604 ≤ d := sorry

end FormalAtlas

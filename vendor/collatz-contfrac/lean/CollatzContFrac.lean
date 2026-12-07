module

-- SPDX-License-Identifier: MIT
public import FormalAtlas.CollatzCycleBounds

/-!
# FormalAtlas.CollatzContFrac — Continued-Fraction Route to Collatz Cycle Bounds

Replaces the `o`-by-`o` window search of `CollatzCycleBounds` by a theorem.

  1. `cf_best_upper_approx` — **best one-sided approximation (integer form).** If `p/q > log₂3 > p'/q'`
     form a unimodular (Farey-neighbour) pair, `p q' = p' q + 1`, then every `(d, o)` with
     `0 ≤ o < q + q'` and `3^o < 2^d` satisfies `p·o ≤ d·q`, i.e. `d/o ≥ p/q`.
  2. `cf_cycle_exclusion` — combined with the Eliahou sandwich `2^d L^o ≤ (3L+1)^o`: if
     `2^p L^q > (3L+1)^q`, no `o < q + q'` is possible.
  3. `cf_pow3_up_sound`, `cf_pow3_lo_sound` — interval exponentiation certificates
     `3^n ≤ m·2^e` / `m·2^e ≤ 3^n` with 128-bit mantissas (each step a small integer inequality),
     and `cf_bernoulli` `(N+1)^n (N+1-n) ≤ N^n (N+1)`; together they certify
     `2^p L^q > (3L+1)^q` and `2^{p'} < 3^{q'}` for `q, q'` of size `10^10`.
  4. `collatz_nontrivial_cycle_odd_steps_ge_971_cf` — unconditional cross-check (`B = 2^18`).
  5. `collatz_nontrivial_cycle_odd_steps_ge_of_barina` — conditional on the stated hypothesis that all
     `1 ≤ n ≤ 2^71` reach 1: every nontrivial positive cycle has `≥ 72 057 431 991` odd steps and
     period `≥ 114 208 327 604`.

Explicit non-claim: proves NO part of the Collatz Conjecture (status: OPEN). Zero `sorry`, zero
`native_decide`; finite checks use `decide +kernel` on literal certificates.
-/

namespace FormalAtlas

-- ============================================================================
-- 1. Best one-sided approximation from a unimodular pair
-- ============================================================================

/-- **Best upper approximation.** Let `p q' = p' q + 1`, `3^q < 2^p` and `2^{p'} < 3^{q'}`
    (so `p'/q' < log₂3 < p/q` are Farey neighbours). Then every `o < q + q'` and `d` with
    `3^o < 2^d` satisfy `p·o ≤ d·q`. -/
public theorem cf_best_upper_approx (p q p' q' d o : Nat)
    (hdet : p * q' = p' * q + 1) (hU : 3 ^ q < 2 ^ p) (hV : 2 ^ p' < 3 ^ q')
    (ho : o < q + q') (hsub : 3 ^ o < 2 ^ d) : p * o ≤ d * q := by
  apply Nat.le_of_not_lt
  intro hlt
  obtain ⟨B, hB⟩ : ∃ B, B + d * q = p * o := ⟨p * o - d * q, by omega⟩
  have hB1 : 1 ≤ B := by omega
  by_cases ha : o * p' < d * q'
  · obtain ⟨A, hA⟩ : ∃ A, A + o * p' = d * q' := ⟨d * q' - o * p', by omega⟩
    have hA1 : 1 ≤ A := by omega
    have key : A * q + B * q' = o := by grind
    have h1 : q ≤ A * q := Nat.le_mul_of_pos_left q hA1
    have h2 : q' ≤ B * q' := Nat.le_mul_of_pos_left q' hB1
    omega
  · obtain ⟨A, hA⟩ : ∃ A, A + d * q' = o * p' := ⟨o * p' - d * q', by omega⟩
    have kd : d + A * p = B * p' := by grind
    have ko : o + A * q = B * q' := by grind
    have hB0 : B ≠ 0 := by omega
    have e1 : 2 ^ d * (2 ^ p) ^ A = (2 ^ p') ^ B := by
      rw [← Nat.pow_mul, ← Nat.pow_mul, ← Nat.pow_add, Nat.mul_comm p A, Nat.mul_comm p' B, kd]
    have e2 : 3 ^ o * (3 ^ q) ^ A = (3 ^ q') ^ B := by
      rw [← Nat.pow_mul, ← Nat.pow_mul, ← Nat.pow_add, Nat.mul_comm q A, Nat.mul_comm q' B, ko]
    have l1 : (2 ^ p') ^ B < (3 ^ q') ^ B := Nat.pow_lt_pow_left hV hB0
    have l2 : (3 ^ q) ^ A ≤ (2 ^ p) ^ A := Nat.pow_le_pow_left (Nat.le_of_lt hU) A
    have l3 : 3 ^ o * (3 ^ q) ^ A ≤ 3 ^ o * (2 ^ p) ^ A := Nat.mul_le_mul_left _ l2
    have l4 : 2 ^ d * (2 ^ p) ^ A < 3 ^ o * (2 ^ p) ^ A := by omega
    have l5 : 2 ^ d < 3 ^ o := by
      rw [Nat.mul_comm (2 ^ d), Nat.mul_comm (3 ^ o)] at l4
      exact Nat.lt_of_mul_lt_mul_left l4
    omega

-- ============================================================================
-- 2. Exclusion of the window `o < q + q'` from the Eliahou sandwich
-- ============================================================================

/-- **Continued-fraction cycle exclusion.** If `3^o < 2^d`, `d ≥ 1`, `2^d L^o ≤ (3L+1)^o`, and a
    Farey pair `(p/q, p'/q')` around `log₂3` has `(3L+1)^q < 2^p L^q`, then `o ≥ q + q'`. -/
public theorem cf_cycle_exclusion (L p q p' q' d o : Nat)
    (hdet : p * q' = p' * q + 1) (hU : 3 ^ q < 2 ^ p) (hV : 2 ^ p' < 3 ^ q')
    (hcert : (3 * L + 1) ^ q < 2 ^ p * L ^ q)
    (hd : 1 ≤ d) (hsub : 3 ^ o < 2 ^ d) (hsand : 2 ^ d * L ^ o ≤ (3 * L + 1) ^ o) :
    q + q' ≤ o := by
  apply Nat.le_of_not_lt
  intro ho
  have hbest := cf_best_upper_approx p q p' q' d o hdet hU hV ho hsub
  by_cases ho0 : o = 0
  · subst ho0
    have : 2 ≤ 2 ^ d := by
      have := Nat.pow_le_pow_right (show 0 < 2 by omega) hd
      simpa using this
    simp at hsand; omega
  · -- (2^p L^q)^o ≤ (2^d L^o)^q ≤ ((3L+1)^o)^q = ((3L+1)^q)^o
    have s1 : (2 ^ p * L ^ q) ^ o ≤ (2 ^ d * L ^ o) ^ q := by
      rw [Nat.mul_pow, Nat.mul_pow, ← Nat.pow_mul, ← Nat.pow_mul, ← Nat.pow_mul, ← Nat.pow_mul,
        Nat.mul_comm q o]
      exact Nat.mul_le_mul_right _ (Nat.pow_le_pow_right (by omega) hbest)
    have s2 : (2 ^ d * L ^ o) ^ q ≤ ((3 * L + 1) ^ o) ^ q := Nat.pow_le_pow_left hsand q
    have s3 : ((3 * L + 1) ^ o) ^ q = ((3 * L + 1) ^ q) ^ o := by
      rw [← Nat.pow_mul, ← Nat.pow_mul, Nat.mul_comm o q]
    have : (2 ^ p * L ^ q) ^ o ≤ ((3 * L + 1) ^ q) ^ o := by omega
    have := (Nat.pow_le_pow_iff_left ho0).mp this
    omega

-- ============================================================================
-- 3. Certificates: Bernoulli inequality and interval exponentiation of 3
-- ============================================================================

/-- **Bernoulli (integer form).** `(N+1)^n · (N+1-n) ≤ N^n · (N+1)`, i.e.
    `(1 + 1/N)^n ≤ (N+1)/(N+1-n)`. -/
public theorem cf_bernoulli (N n : Nat) : (N + 1) ^ n * (N + 1 - n) ≤ N ^ n * (N + 1) := by
  induction n with
  | zero => simp
  | succ n ih =>
    by_cases hn : N + 1 ≤ n + 1
    · have : N + 1 - (n + 1) = 0 := by omega
      rw [this, Nat.mul_zero]; exact Nat.zero_le _
    · obtain ⟨c, hc⟩ : ∃ c, N = c + n := ⟨N - n, by omega⟩
      have e1 : N + 1 - (n + 1) = c := by omega
      have e2 : N + 1 - n = c + 1 := by omega
      rw [e2] at ih
      rw [e1, Nat.pow_succ, Nat.pow_succ]
      -- (N+1)^n (N+1) c ≤ (N+1)^n (c+1) N ≤ N^n (N+1) N
      have k : (N + 1) * c ≤ (c + 1) * N := by
        subst hc
        have : (c + 1) * (c + n) = (c + n + 1) * c + n := by grind
        omega
      calc (N + 1) ^ n * (N + 1) * c = (N + 1) ^ n * ((N + 1) * c) := Nat.mul_assoc _ _ _
        _ ≤ (N + 1) ^ n * ((c + 1) * N) := Nat.mul_le_mul_left _ k
        _ = ((N + 1) ^ n * (c + 1)) * N := (Nat.mul_assoc _ _ _).symm
        _ ≤ (N ^ n * (N + 1)) * N := Nat.mul_le_mul_right _ ih
        _ = N ^ n * N * (N + 1) := by rw [Nat.mul_assoc, Nat.mul_comm (N + 1) N, ← Nat.mul_assoc]

/-- Upper chain checker. State `(n, m, e)` with invariant `3^n ≤ m·2^e`; entry `(t, m', e')`
    moves to `(2n+t, m', e')` provided `2e ≤ e'` and `m²·3^t ≤ m'·2^{e'-2e}`. The final state must
    be `(N, M, E)`. -/
@[expose] public def cfUpOK : Nat → Nat → Nat → List (Nat × Nat × Nat) → Nat → Nat → Nat → Bool
  | n, m, e, [], N, M, E => n == N && m == M && e == E
  | n, m, e, (t, m', e') :: rest, N, M, E =>
      decide (2 * e ≤ e') && decide (m * m * 3 ^ t ≤ m' * 2 ^ (e' - 2 * e)) &&
        cfUpOK (2 * n + t) m' e' rest N M E

/-- Lower chain checker (invariant `m·2^e ≤ 3^n`). -/
@[expose] public def cfLoOK : Nat → Nat → Nat → List (Nat × Nat × Nat) → Nat → Nat → Nat → Bool
  | n, m, e, [], N, M, E => n == N && m == M && e == E
  | n, m, e, (t, m', e') :: rest, N, M, E =>
      decide (2 * e ≤ e') && decide (m' * 2 ^ (e' - 2 * e) ≤ m * m * 3 ^ t) &&
        cfLoOK (2 * n + t) m' e' rest N M E

theorem cf_sq_pow3 (n t : Nat) : 3 ^ (2 * n + t) = 3 ^ n * 3 ^ n * 3 ^ t := by
  rw [Nat.pow_add, Nat.two_mul, Nat.pow_add]

theorem cf_split2 (e e' : Nat) (h : 2 * e ≤ e') : 2 ^ e' = 2 ^ (e' - 2 * e) * (2 ^ e * 2 ^ e) := by
  rw [← Nat.pow_add, ← Nat.pow_add]; congr 1; omega

public theorem cf_pow3_up_sound (l : List (Nat × Nat × Nat)) :
    ∀ n m e N M E, cfUpOK n m e l N M E = true → 3 ^ n ≤ m * 2 ^ e → 3 ^ N ≤ M * 2 ^ E := by
  induction l with
  | nil =>
    intro n m e N M E h hi
    simp only [cfUpOK, Bool.and_eq_true, beq_iff_eq] at h
    obtain ⟨⟨rfl, rfl⟩, rfl⟩ := h; exact hi
  | cons hd rest ih =>
    obtain ⟨t, m', e'⟩ := hd
    intro n m e N M E h hi
    simp only [cfUpOK, Bool.and_eq_true, decide_eq_true_eq] at h
    obtain ⟨⟨he, hm⟩, hr⟩ := h
    apply ih (2 * n + t) m' e' N M E hr
    rw [cf_sq_pow3, cf_split2 e e' he]
    calc 3 ^ n * 3 ^ n * 3 ^ t ≤ (m * 2 ^ e) * (m * 2 ^ e) * 3 ^ t :=
          Nat.mul_le_mul_right _ (Nat.mul_le_mul hi hi)
      _ = (m * m * 3 ^ t) * (2 ^ e * 2 ^ e) := by
          simp only [Nat.mul_assoc, Nat.mul_comm, Nat.mul_left_comm]
      _ ≤ (m' * 2 ^ (e' - 2 * e)) * (2 ^ e * 2 ^ e) := Nat.mul_le_mul_right _ hm
      _ = m' * (2 ^ (e' - 2 * e) * (2 ^ e * 2 ^ e)) := Nat.mul_assoc _ _ _

public theorem cf_pow3_lo_sound (l : List (Nat × Nat × Nat)) :
    ∀ n m e N M E, cfLoOK n m e l N M E = true → m * 2 ^ e ≤ 3 ^ n → M * 2 ^ E ≤ 3 ^ N := by
  induction l with
  | nil =>
    intro n m e N M E h hi
    simp only [cfLoOK, Bool.and_eq_true, beq_iff_eq] at h
    obtain ⟨⟨rfl, rfl⟩, rfl⟩ := h; exact hi
  | cons hd rest ih =>
    obtain ⟨t, m', e'⟩ := hd
    intro n m e N M E h hi
    simp only [cfLoOK, Bool.and_eq_true, decide_eq_true_eq] at h
    obtain ⟨⟨he, hm⟩, hr⟩ := h
    apply ih (2 * n + t) m' e' N M E hr
    rw [cf_sq_pow3, cf_split2 e e' he]
    calc m' * (2 ^ (e' - 2 * e) * (2 ^ e * 2 ^ e))
          = (m' * 2 ^ (e' - 2 * e)) * (2 ^ e * 2 ^ e) := (Nat.mul_assoc _ _ _).symm
      _ ≤ (m * m * 3 ^ t) * (2 ^ e * 2 ^ e) := Nat.mul_le_mul_right _ hm
      _ = (m * 2 ^ e) * (m * 2 ^ e) * 3 ^ t := by
          simp only [Nat.mul_assoc, Nat.mul_comm, Nat.mul_left_comm]
      _ ≤ 3 ^ n * 3 ^ n * 3 ^ t := Nat.mul_le_mul_right _ (Nat.mul_le_mul hi hi)

/-- The full numeric certificate for a Farey pair `(p/q, p'/q')` and odd-element bound `L`:
    unimodularity, an upper chain `3^q ≤ m 2^e` with `m (3L+1) < 2^{p-e} (3L+1-q)`, and a lower
    chain `mv 2^ev ≤ 3^{q'}` with `2^{p'-ev} < mv`. -/
@[expose] public def cfCycleCert (L p q p' q' m e mv ev : Nat)
    (cu cl : List (Nat × Nat × Nat)) : Bool :=
  p * q' == p' * q + 1 &&
  cfUpOK 0 1 0 cu q m e && decide (e ≤ p) &&
  decide (m * (3 * L + 1) < 2 ^ (p - e) * (3 * L + 1 - q)) &&
  cfLoOK 0 1 0 cl q' mv ev && decide (ev ≤ p') && decide (2 ^ (p' - ev) < mv)

theorem cf_two_pow_split (p e : Nat) (h : e ≤ p) : 2 ^ p = 2 ^ (p - e) * 2 ^ e := by
  rw [← Nat.pow_add]; congr 1; omega

/-- **Certificate soundness.** A passing `cfCycleCert` yields the four hypotheses of
    `cf_cycle_exclusion`. -/
public theorem cfCycleCert_sound (L p q p' q' m e mv ev : Nat) (cu cl : List (Nat × Nat × Nat))
    (hL : 1 ≤ L) (h : cfCycleCert L p q p' q' m e mv ev cu cl = true) :
    p * q' = p' * q + 1 ∧ 3 ^ q < 2 ^ p ∧ 2 ^ p' < 3 ^ q' ∧ (3 * L + 1) ^ q < 2 ^ p * L ^ q := by
  simp only [cfCycleCert, Bool.and_eq_true, beq_iff_eq, decide_eq_true_eq] at h
  obtain ⟨⟨⟨⟨⟨⟨hdet, hup⟩, he⟩, hc⟩, hlo⟩, hev⟩, hv⟩ := h
  have u := cf_pow3_up_sound cu 0 1 0 q m e hup (by simp)
  have lo := cf_pow3_lo_sound cl 0 1 0 q' mv ev hlo (by simp)
  have hp := cf_two_pow_split p e he
  have hpv := cf_two_pow_split p' ev hev
  have hqb : q < 3 * L + 1 := by
    apply Nat.lt_of_not_le; intro hq
    have : 3 * L + 1 - q = 0 := by omega
    rw [this, Nat.mul_zero] at hc; omega
  have hpos : 0 < 3 * L + 1 - q := by omega
  -- m < 2^(p-e)
  have hm : m < 2 ^ (p - e) := by
    apply Nat.lt_of_not_le; intro hle
    have : 2 ^ (p - e) * (3 * L + 1 - q) ≤ m * (3 * L + 1) :=
      Nat.mul_le_mul hle (Nat.sub_le _ _)
    omega
  have h2e : 0 < 2 ^ e := Nat.pow_pos (by omega)
  refine ⟨hdet, ?_, ?_, ?_⟩
  · rw [hp]
    exact Nat.lt_of_le_of_lt u (Nat.mul_lt_mul_of_pos_right hm h2e)
  · rw [hpv]
    exact Nat.lt_of_lt_of_le (Nat.mul_lt_mul_of_pos_right hv (Nat.pow_pos (by omega))) lo
  · -- 3^q (3L+1)^q (b-q) ≤ 3^q (3L)^q b ≤ m 2^e (3L)^q b < 2^p (3L)^q (b-q)
    have hb := cf_bernoulli (3 * L) q
    have hX : 0 < 3 ^ q * (3 * L + 1 - q) := Nat.mul_pos (Nat.pow_pos (by omega)) hpos
    apply Nat.lt_of_mul_lt_mul_left (a := 3 ^ q * (3 * L + 1 - q))
    calc 3 ^ q * (3 * L + 1 - q) * (3 * L + 1) ^ q
          = 3 ^ q * ((3 * L + 1) ^ q * (3 * L + 1 - q)) := by
            simp only [Nat.mul_comm, Nat.mul_left_comm]
      _ ≤ 3 ^ q * ((3 * L) ^ q * (3 * L + 1)) := Nat.mul_le_mul_left _ hb
      _ ≤ (m * 2 ^ e) * ((3 * L) ^ q * (3 * L + 1)) := Nat.mul_le_mul_right _ u
      _ = (m * (3 * L + 1)) * (2 ^ e * (3 * L) ^ q) := by
            simp only [Nat.mul_assoc, Nat.mul_comm, Nat.mul_left_comm]
      _ < (2 ^ (p - e) * (3 * L + 1 - q)) * (2 ^ e * (3 * L) ^ q) :=
            Nat.mul_lt_mul_of_pos_right hc (Nat.mul_pos h2e (Nat.pow_pos (by omega)))
      _ = 3 ^ q * (3 * L + 1 - q) * (2 ^ p * L ^ q) := by
            rw [hp, Nat.mul_pow]
            simp only [Nat.mul_assoc, Nat.mul_comm, Nat.mul_left_comm]

/-- Period certificate: `m 2^e ≤ 3^K` (lower chain) and `2^{D-1-e} ≤ m` give `2^{D-1} ≤ 3^K`. -/
@[expose] public def cfPeriodCert (K D m e : Nat) (ck : List (Nat × Nat × Nat)) : Bool :=
  cfLoOK 0 1 0 ck K m e && decide (e + 1 ≤ D) && decide (2 ^ (D - 1 - e) ≤ m)

public theorem cfPeriodCert_sound (K D m e : Nat) (ck : List (Nat × Nat × Nat))
    (h : cfPeriodCert K D m e ck = true) : 2 ^ (D - 1) ≤ 3 ^ K := by
  simp only [cfPeriodCert, Bool.and_eq_true, decide_eq_true_eq] at h
  obtain ⟨⟨hlo, he⟩, hm⟩ := h
  have lo := cf_pow3_lo_sound ck 0 1 0 K m e hlo (by simp)
  have : 2 ^ (D - 1) = 2 ^ (D - 1 - e) * 2 ^ e := by rw [← Nat.pow_add]; congr 1; omega
  rw [this]; exact Nat.le_trans (Nat.mul_le_mul_right _ hm) lo

/-- **Generic cycle bound from certificates.** If every odd element of a positive cycle is
    `≥ L ≥ 1` and the certificates pass, the cycle has `≥ q + q'` odd steps and period `≥ D`
    whenever `2^{D-1} ≤ 3^{q+q'}`. -/
public theorem cf_cycle_bound_of_cert (L p q p' q' m e mv ev D mk ek : Nat)
    (cu cl ck : List (Nat × Nat × Nat))
    (hc : cfCycleCert L p q p' q' m e mv ev cu cl = true)
    (hpc : cfPeriodCert (q + q') D mk ek ck = true)
    (d : Nat) (x : Int) (hd : 1 ≤ d) (hx : 0 < x) (hL : 1 ≤ L) (hcyc : iter T d x = x)
    (hodd : ∀ i, i < d → parityBit (iter T i x) = true → (L : Int) ≤ iter T i x) :
    q + q' ≤ oddCount T d x ∧ D ≤ d := by
  have ⟨hs1, hs2⟩ := collatz_cycle_ratio_sandwich d x (L : Int) hd hx (by omega) hcyc hodd
  have hsubN : 3 ^ oddCount T d x < 2 ^ d := by exact_mod_cast hs1
  have hsandN : 2 ^ d * L ^ oddCount T d x ≤ (3 * L + 1) ^ oddCount T d x := by exact_mod_cast hs2
  have ⟨hdet, hU, hV, hcert⟩ := cfCycleCert_sound L p q p' q' m e mv ev cu cl hL hc
  have ho := cf_cycle_exclusion L p q p' q' d (oddCount T d x) hdet hU hV hcert hd hsubN hsandN
  refine ⟨ho, ?_⟩
  have hD := cfPeriodCert_sound (q + q') D mk ek ck hpc
  have h3 : 3 ^ (q + q') ≤ 3 ^ (oddCount T d x) := Nat.pow_le_pow_right (by omega) ho
  have : 2 ^ (D - 1) < 2 ^ d := by omega
  have := (Nat.pow_lt_pow_iff_right (by omega)).mp this
  omega

-- ============================================================================
-- 4. Certificates (generated by scripts/gen.py; 128-bit mantissas)
-- ============================================================================

@[expose] public def c18_up : List (Nat × Nat × Nat) := [(1, 3, 0), (0, 9, 0), (0, 81, 0), (1, 19683, 0), (1, 1162261467, 0), (0, 1350851717672992089, 0), (0, 1824800363140073127359051977856583921, 0), (1, 240493017062571660772163375622796335713, 115), (0, 339934694701922439619874702371784251128, 357)]
@[expose] public def c18_lo : List (Nat × Nat × Nat) := [(1, 3, 0), (0, 9, 0), (1, 243, 0), (0, 59049, 0), (0, 3486784401, 0), (1, 36472996377170786403, 0), (1, 249427399636708745595890417223271814701, 4), (0, 182830595227360934218052782780200730485, 136), (0, 196466404378558720448628559605696799824, 399), (1, 170148610984627500158205977416279639408, 927)]
@[expose] public def c18_K : List (Nat × Nat × Nat) := [(1, 3, 0), (1, 27, 0), (1, 2187, 0), (1, 14348907, 0), (0, 205891132094649, 0), (0, 42391158275216203514294433201, 0), (1, 292248370671908130156011628262647862033, 64), (0, 250994816255727549770602142836154237206, 256), (1, 277703477661613055742014997976536543612, 641), (1, 339949534572586197889220083525661809121, 1411)]
-- final states: up (306, 339934694701922439619874702371784251128, 357); lo (665, 170148610984627500158205977416279639408, 927); K (971, 339949534572586197889220083525661809121, 1411)

@[expose] public def c40_up : List (Nat × Nat × Nat) := [(1, 3, 0), (0, 9, 0), (1, 243, 0), (1, 177147, 0), (1, 94143178827, 0), (0, 8862938119652501095929, 0), (1, 224738136614197001933162433572646749670, 20), (0, 296854817990356662230702850777956339864, 167), (0, 258969583882559258973487053363982248706, 462), (0, 197087042690895296210921246820564780944, 1052), (0, 228300412672677075330844987796944115124, 2231), (1, 229755124684250154479509891206490310063, 4591), (0, 310256554263007196005617863788608889556, 9309), (0, 282880157247522815593601629963734843012, 18746), (1, 176370841858025443786231896821757720303, 37622), (0, 182828596963039080279620754947784095533, 75371), (0, 196462109805646678982833057473146249261, 150869), (1, 340282344970173444125912616851586514046, 301866)]
@[expose] public def c40_lo : List (Nat × Nat × Nat) := [(1, 3, 0), (0, 9, 0), (1, 243, 0), (0, 59049, 0), (0, 3486784401, 0), (0, 12157665459056928801, 0), (0, 147808829414345923316083210206383297601, 0), (1, 192611655877384358682393055110005707838, 128), (1, 327074690782736988856407084344839340383, 384), (0, 314379655691881193511911162342025587121, 896), (0, 290448690619073679708535187749692572521, 1920), (1, 185934792872917433993359528624410605518, 3970), (1, 304791701493546457157508203122335281457, 8068), (0, 273002630550395628030188685110344309363, 16264), (1, 328537900575754557575029833611994167126, 32657), (0, 317198781386761100958647562844663824738, 65442), (0, 295681106910318580543334521939823144266, 131012), (0, 256925793054755006504014209791650197564, 262152), (0, 193988491775572444418565488269990208044, 524432), (1, 331767425522563313316747563119180443334, 1048992), (0, 323465554897363455735751423013239240919, 2098112), (0, 307479832563199137261116505970234670823, 4196352), (0, 277839396406512554095072440487579960012, 8392832), (1, 170141192358941831283015647111621881423, 16785794)]
@[expose] public def c40_K : List (Nat × Nat × Nat) := [(1, 3, 0), (0, 9, 0), (1, 243, 0), (0, 59049, 0), (0, 3486784401, 0), (1, 36472996377170786403, 0), (0, 332569866182278327461187222964362419602, 2), (0, 325032169293086105276538280498134631976, 132), (1, 232849071856069594605781996569714725721, 394), (0, 318668820572946612093283805897156562889, 915), (0, 298428091129820503911718872607249005181, 1958), (0, 261721835254779986197011478516218750986, 4044), (0, 201298467707688074950601128811074566764, 8216), (0, 238161462600134342504940662924043591342, 16559), (1, 250031537548111217010450305828934390685, 33247), (0, 183717335500953313298402153080660559385, 66622), (0, 198376775552474201240872206305068567906, 133371), (1, 173473630596939454932198350736679766204, 266871), (0, 176871348255757659709465965219803089138, 533869), (1, 275801600743049441451291878742109322245, 1067866), (1, 335309130152937752331292977474752970496, 2135861), (0, 330408577386092883246981754797726771918, 4271850), (1, 240615967699407019813508294399847709142, 8543830), (0, 340282362767117495192114572229061789405, 17087787)]
-- final states: up (190537, 340282344970173444125912616851586514046, 301866); lo (10590737, 170141192358941831283015647111621881423, 16785794); K (10781274, 340282362767117495192114572229061789405, 17087787)

@[expose] public def c60_up : List (Nat × Nat × Nat) := [(1, 3, 0), (0, 9, 0), (1, 243, 0), (0, 59049, 0), (0, 3486784401, 0), (0, 12157665459056928801, 0), (1, 221713244121518884974124815309574946402, 1), (1, 216688112862057403517692186998756421319, 131), (1, 206976952760950750760695108061968645089, 391), (1, 188840782561746140499723736827944629867, 911), (1, 314393379955695674902880787602698540462, 1950), (1, 217855537713474332868558454707601890811, 4030), (0, 278950894469675418251443028282975189764, 8187), (1, 171505216894278450383974881128955278587, 16504), (1, 259320278815277968490612952915789450850, 33136), (0, 197621192109721449767611251903873000065, 66400), (1, 172154684024259067564684386454841677219, 132929), (1, 261288019414580106525740599850770861584, 265986), (0, 200631698043455307806131392989162250507, 532100), (0, 236586330488013020036233860232921666984, 1064327), (1, 246735199418024039278714167132984629642, 2128783), (1, 268357684161151101220473292404328356678, 4257695), (0, 211635552262008217924300806216163930463, 8515518), (0, 263249649910021183283042042373758590196, 17031163), (0, 203655507644479366602938088826903000912, 34062454), (1, 182828599829713188218442378857307810616, 68125037), (0, 196462115966530229383302186777315371221, 136250201), (1, 340282366312099748018878781913073942691, 272500530)]
@[expose] public def c60_lo : List (Nat × Nat × Nat) := [(1, 3, 0), (1, 27, 0), (0, 729, 0), (1, 1594323, 0), (0, 2541865828329, 0), (1, 19383245667680019896796723, 0), (1, 256279835830561928782285688338882601647, 42), (1, 289521412089212569840840780110958053152, 213), (0, 246332623158246333906819877320053385994, 554), (0, 178321791343719531812947068027621082507, 1236), (1, 280343600132132424676833829381737296314, 2600), (1, 173222024798537148037414046406065187079, 5330), (0, 176358652649648529758367769914943374909, 10787), (0, 182803326812557045231099435785220611987, 21701), (0, 196407804472000095913723843515449743533, 43529), (1, 340094251781852207283848759747916187152, 87186), (0, 339906240636710373335958694102008287992, 174500), (0, 339530530098331729764043560106841598608, 349128), (0, 338780354421475632981765683164694148747, 698384), (0, 337284971832251632918978859185153024040, 1396896), (0, 334313979455521285772738753860602298041, 2793920), (0, 328450274607836178962609867907309762434, 5587968), (1, 237772200480405386635409685628724272772, 11176066), (1, 249214879246577148217802964537286086830, 22352261), (1, 273778758799084095370538748146202695133, 44704651), (1, 330408578533466032831022705061689732750, 89409431), (1, 240615969370527687218134069931722641796, 178818992), (0, 170141183746880253583988740118593148305, 357638112)]
@[expose] public def c60_K : List (Nat × Nat × Nat) := [(1, 3, 0), (0, 9, 0), (1, 243, 0), (1, 177147, 0), (1, 94143178827, 0), (1, 26588814358957503287787, 0), (0, 337107204921295502899743650358970124503, 21), (1, 250471252679363433757155530343900661757, 172), (1, 276546132788650927429207121927260340773, 473), (0, 224747947571809001928008505102183797284, 1074), (0, 296880736987917634080867335323420959962, 2275), (1, 194261106133734592666047037612102203523, 4680), (0, 221800369485910122339017120527245307345, 9487), (0, 289144596878370474968516260029948115837, 19101), (1, 184268873510378241370656184633726483338, 38332), (1, 299354486557978931375015904094189497985, 76792), (1, 197511943022334122984636599584274585729, 153714), (1, 171964395287876938094441418430851306942, 307557), (1, 260710716640770769238777249555013440710, 615242), (0, 199746106112916813457180951788256076224, 1230612), (1, 175876760534036200347787067842763702604, 2461353), (0, 181805687881168594800832863674156800009, 4922833), (0, 194269885007732599105792740666501787435, 9845793), (0, 221820416746345124428425221839088021217, 19691713), (0, 289196867476558977090569751772059450197, 39383553), (0, 245780670080052114146936873847477244114, 78767234), (0, 177523561774902988351694271366444916932, 157534596), (1, 277839389126236450995849783960427393460, 315069320), (1, 340282366884921790698579187913816391738, 630138769)]
-- final states: up (171928773, 340282366312099748018878781913073942691, 272500530); lo (225644606, 170141183746880253583988740118593148305, 357638112); K (397573379, 340282366884921790698579187913816391738, 630138769)

@[expose] public def c71_up : List (Nat × Nat × Nat) := [(1, 3, 0), (1, 27, 0), (0, 729, 0), (0, 531441, 0), (0, 282429536481, 0), (1, 239299329230617529590083, 0), (0, 213325653114257310428744028742785781913, 28), (0, 267471010551644448060009348077202513315, 183), (0, 210239343674659878049714940191476577900, 494), (1, 194840752528713990009708628638322616340, 1117), (0, 223125983220728617005892439677100224117, 2361), (0, 292611132564409434792687059924458161976, 4849), (1, 188713734292290824099281035362123772882, 9828), (1, 313970487211425252548172782986611782553, 19784), (0, 289693138471331171590378249693667969938, 39696), (1, 184968696519767954145840597807792347729, 79522), (0, 201088401975123187573045725184274769333, 159171), (1, 178248490106029179409917790151935404467, 318471), (1, 280113170534586426145549785272329337285, 637070), (1, 172937380689715309157310682599997359514, 1274270), (0, 175779532218713039887066454755140471098, 2548667), (0, 181604731544661849576521293851930169000, 5097461), (0, 193840655440552808218053197683157827043, 10195049), (0, 220841297429632262790770580399967431884, 20390225), (0, 286649461690941951890456400857213616682, 40780577), (0, 241469796484628810631366849731411956097, 81561282), (1, 257026230047979456857202919696940306073, 163122693), (1, 291210283082457867055983400128164529485, 326245515), (0, 249214879220199376030660979618970064078, 652491158), (1, 273778758741128697597091100156050286137, 1304982445), (1, 330408578393579646621694122435343044380, 2609965019), (1, 240615969166786618740014880840172922924, 5219930168), (0, 340282366917493742418634669276641992753, 10439860463)]
@[expose] public def c71_lo : List (Nat × Nat × Nat) := [(1, 3, 0), (1, 27, 0), (1, 2187, 0), (1, 14348907, 0), (0, 205891132094649, 0), (0, 42391158275216203514294433201, 0), (1, 292248370671908130156011628262647862033, 64), (1, 188246112191795662327951607127115677904, 258), (1, 312416412369314687709766872723603611562, 644), (1, 215124314846714703351772084106082863582, 1418), (1, 204000303881544445971814058900108209927, 2965), (0, 244597593230163517268137549552767537276, 6057), (0, 175818638959593887629504134585365869863, 12242), (1, 272528318925084309594239808058806446145, 24612), (0, 218264864230795779663906287302623148402, 49352), (1, 210000086349271521200647079401212697461, 98833), (1, 194397538134621035815547833419498417865, 197795), (0, 222112025226283317043303009784924533216, 395717), (1, 217468299326761920596966803102168300161, 791563), (0, 277960104956376394925162924008551723654, 1583253), (0, 227052082205925374325326610477873783306, 3166634), (1, 227249424502316717672911782983191749917, 6333397), (0, 303526165072389826538663992583460224593, 12666921), (0, 270740249391049927641409827493947029892, 25333970), (0, 215410170393456119846426062847109004504, 50668068), (1, 204542812174508496472365323279294674824, 101336265), (1, 184425198361704505726790009742940357016, 202672659), (1, 299862617906292400484534108682460436675, 405345446), (0, 264244046587658337636550938113292804575, 810691020), (1, 307795479334565721007166582132951086253, 1621382169), (0, 278410127318782304914074661345571008289, 3242764466), (0, 227787880092152506095294729998792189947, 6485529060), (1, 228724685853024518077770345105980439292, 12971058249), (0, 307479828543214923423891857297683433748, 25942116625), (0, 277839389141580926389395053646950435825, 51884233378), (1, 170141183461253962891252986595347996526, 103768466886)]
@[expose] public def c71_K : List (Nat × Nat × Nat) := [(1, 3, 0), (0, 9, 0), (0, 81, 0), (0, 6561, 0), (0, 43046721, 0), (1, 5559060566555523, 0), (1, 92709463147897837085761925410587, 0), (0, 222176694428800862214433158496184123678, 85), (0, 290126602762097746830566934355976429053, 297), (0, 247363524569091187366631666803233432193, 722), (1, 269726200512147128374525217470103633167, 1573), (1, 320699352868417893453877242679175153220, 3275), (0, 302243327683558278647102124821707830787, 6678), (1, 201342410031024410713937449749303304688, 13486), (1, 178699089423519742516911038292941627787, 27101), (1, 281531172329724635932051803237252017624, 54330), (1, 174692715590588646001519582206823566055, 108790), (0, 179366008039463117312652155393579976776, 217707), (1, 283636485173688060169124743222984360569, 435542), (0, 236420289566092968130126037099564706199, 871212), (1, 246388993753686813255145572554854226726, 1742553), (0, 178403414764830196368537980820096195364, 3485234), (0, 187066868540660703355223563057575794449, 6970595), (1, 308514487150073600019563628620444145322, 13941318), (0, 279712374292927786549064290836455172442, 27882764), (0, 229923792527178046759448256152139126349, 55765656), (1, 233034189436989734497725094108648400273, 111531441), (1, 239381784330770564478052745876387174067, 223063011), (1, 252600388265332309882659789524685753154, 446126151), (1, 281267686873508802422936509177499084237, 892252431), (0, 232487837659701719280482902049788442446, 1784504990), (1, 238260632553913624330737818396174411507, 3569010109), (1, 250239806158603894562404644013442637868, 7138020347), (0, 184023524794762093172450670853527567400, 14276040822), (1, 298557853446663309758787612658944268271, 28552081772), (1, 196462116141745487024371152959993354472, 57104163674), (1, 340282366919063204737750147171882830956, 114208327476)]
-- final states: up (6586818670, 340282366917493742418634669276641992753, 10439860463); lo (65470613321, 170141183461253962891252986595347996526, 103768466886); K (72057431991, 340282366919063204737750147171882830956, 114208327476)

theorem cf_cert18 : cfCycleCert 262145 485 306 1054 665 339934694701922439619874702371784251128 357 170148610984627500158205977416279639408 927
    c18_up c18_lo = true := by decide +kernel

theorem cf_period18 : cfPeriodCert 971 1539 339949534572586197889220083525661809121 1411 c18_K = true := by decide +kernel

theorem cf_cert71 : cfCycleCert 2361183241434822606849 10439860591 6586818670 103768467013
    65470613321 340282366917493742418634669276641992753 10439860463 170141183461253962891252986595347996526 103768466886 c71_up c71_lo = true := by decide +kernel

theorem cf_period71 : cfPeriodCert 72057431991 114208327604 340282366919063204737750147171882830956 114208327476 c71_K = true := by
  decide +kernel

-- ============================================================================
-- 5. Headline bounds
-- ============================================================================

/-- **Cross-check (unconditional, `B = 2^18`).** Every nontrivial positive cycle has at least
    `971 = 306 + 665` odd steps and period `≥ 1539`, via the Farey pair
    `485/306 > log₂3 > 1054/665` instead of an `o`-by-`o` window search. -/
public theorem collatz_nontrivial_cycle_odd_steps_ge_971_cf (d : Nat) (x : Int)
    (hd : 1 ≤ d) (hx : 0 < x) (hcyc : iter T d x = x) (h1 : x ≠ 1) (h2 : x ≠ 2) :
    971 ≤ oddCount T d x ∧ 1539 ≤ d := by
  have hgt := collatz_nontrivial_cycle_elements_gt_2pow18 d x hd hx hcyc h1 h2
  exact cf_cycle_bound_of_cert 262145 485 306 1054 665 _ _ _ _ 1539 _ _ c18_up c18_lo c18_K
    cf_cert18 cf_period18 d x hd hx (by omega) hcyc (fun i _ _ => by have := hgt i; omega)

/-- **Conditional bound (Barina's verification as a stated hypothesis).** If every `1 ≤ n ≤ 2^71`
    reaches `1`, every nontrivial positive cycle has at least
    `72 057 431 991 = 6 586 818 670 + 65 470 613 321` odd steps and period `d ≥ 114 208 327 604`. -/
public theorem collatz_nontrivial_cycle_odd_steps_ge_of_barina
    (hver : ∀ n : Int, 1 ≤ n → n ≤ 2 ^ 71 → ∃ k : Nat, iter T k n = 1)
    (d : Nat) (x : Int) (hd : 1 ≤ d) (hx : 0 < x) (hcyc : iter T d x = x)
    (h1 : x ≠ 1) (h2 : x ≠ 2) :
    72057431991 ≤ oddCount T d x ∧ 114208327604 ≤ d := by
  have hgt := collatz_nontrivial_cycle_elements_gt_of_verified (2 ^ 71) hver d x hd hx hcyc h1 h2
  have h71 : (2 : Int) ^ 71 = 2361183241434822606848 := by decide
  exact cf_cycle_bound_of_cert 2361183241434822606849 10439860591 6586818670 103768467013
    65470613321 _ _ _ _ 114208327604 _ _ c71_up c71_lo c71_K cf_cert71 cf_period71 d x hd hx
    (by omega) hcyc (fun i _ _ => by have := hgt i; rw [h71] at this; omega)

/-- **Best-approximation window, explicit.** For every `o < 72 057 431 991` and every `d` with
    `3^o < 2^d`: `d/o ≥ 10439860591/6586818670`; hence `2^d/3^o ≥ 2^(o·(p/q - log₂3))`. -/
public theorem cf_window_71 (d o : Nat) (ho : o < 72057431991) (hsub : 3 ^ o < 2 ^ d) :
    10439860591 * o ≤ d * 6586818670 := by
  have ⟨hdet, hU, hV, _⟩ := cfCycleCert_sound _ _ _ _ _ _ _ _ _ _ _ (by omega) cf_cert71
  exact cf_best_upper_approx _ _ _ _ d o hdet hU hV (by omega) hsub

theorem cf_cert40 : cfCycleCert 1099511627777 301994 190537 16785921 10590737 340282344970173444125912616851586514046 301866 170141192358941831283015647111621881423 16785794
    c40_up c40_lo = true := by decide +kernel

theorem cf_period40 : cfPeriodCert 10781274 17087915 340282362767117495192114572229061789405 17087787 c40_K = true := by decide +kernel

theorem cf_cert60 : cfCycleCert 1152921504606846977 272500658 171928773 357638239 225644606
    340282366312099748018878781913073942691 272500530 170141183746880253583988740118593148305 357638112 c60_up c60_lo = true := by decide +kernel

theorem cf_period60 : cfPeriodCert 397573379 630138897 340282366884921790698579187913816391738 630138769 c60_K = true := by decide +kernel

/-- **Eliahou (1993) reproduced.** If every `1 ≤ n ≤ 2^40` reaches `1`, every nontrivial positive
    cycle has `≥ 10 781 274` odd steps and period `≥ 17 087 915`. -/
public theorem collatz_nontrivial_cycle_bound_of_verified_2pow40
    (hver : ∀ n : Int, 1 ≤ n → n ≤ 2 ^ 40 → ∃ k : Nat, iter T k n = 1)
    (d : Nat) (x : Int) (hd : 1 ≤ d) (hx : 0 < x) (hcyc : iter T d x = x)
    (h1 : x ≠ 1) (h2 : x ≠ 2) :
    10781274 ≤ oddCount T d x ∧ 17087915 ≤ d := by
  have hgt := collatz_nontrivial_cycle_elements_gt_of_verified (2 ^ 40) hver d x hd hx hcyc h1 h2
  have h40 : (2 : Int) ^ 40 = 1099511627776 := by decide
  exact cf_cycle_bound_of_cert 1099511627777 301994 190537 16785921 10590737 _ _ _ _ 17087915 _ _
    c40_up c40_lo c40_K cf_cert40 cf_period40 d x hd hx (by omega) hcyc
    (fun i _ _ => by have := hgt i; rw [h40] at this; omega)

/-- If every `1 ≤ n ≤ 2^60` reaches `1`, every nontrivial positive cycle has `≥ 397 573 379` odd
    steps and period `≥ 630 138 897`. -/
public theorem collatz_nontrivial_cycle_bound_of_verified_2pow60
    (hver : ∀ n : Int, 1 ≤ n → n ≤ 2 ^ 60 → ∃ k : Nat, iter T k n = 1)
    (d : Nat) (x : Int) (hd : 1 ≤ d) (hx : 0 < x) (hcyc : iter T d x = x)
    (h1 : x ≠ 1) (h2 : x ≠ 2) :
    397573379 ≤ oddCount T d x ∧ 630138897 ≤ d := by
  have hgt := collatz_nontrivial_cycle_elements_gt_of_verified (2 ^ 60) hver d x hd hx hcyc h1 h2
  have h60 : (2 : Int) ^ 60 = 1152921504606846976 := by decide
  exact cf_cycle_bound_of_cert 1152921504606846977 272500658 171928773 357638239 225644606
    _ _ _ _ 630138897 _ _ c60_up c60_lo c60_K cf_cert60 cf_period60 d x hd hx (by omega) hcyc
    (fun i _ _ => by have := hgt i; rw [h60] at this; omega)

end FormalAtlas

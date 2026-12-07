theorem t1 (p q p' q' o A B d : Nat) (hdet : p * q' = p' * q + 1)
   (hA : A + o*p' = d*q') (hB : B + d*q = p*o) : A*q + B*q' = o := by
  have h1 : (A + o*p') * q = d*q'*q := by rw [hA]
  have h2 : (B + d*q) * q' = p*o*q' := by rw [hB]
  have h3 : p*o*q' = o*(p'*q) + o := by rw [Nat.mul_comm p o, Nat.mul_assoc, hdet, Nat.mul_add, Nat.mul_one]
  rw [Nat.add_mul] at h1 h2
  have e1 : o*p'*q = o*(p'*q) := Nat.mul_assoc _ _ _
  have e2 : d*q*q' = d*q'*q := by rw [Nat.mul_assoc, Nat.mul_comm q, ← Nat.mul_assoc]
  omega
theorem t2 (p q p' q' o A B d : Nat) (hdet : p * q' = p' * q + 1)
   (hA : A + o*p' = d*q') (hB : B + d*q = p*o) : A*q + B*q' = o := by
  grind

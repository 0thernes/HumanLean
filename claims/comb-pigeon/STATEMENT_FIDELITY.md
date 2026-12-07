# Statement fidelity: comb-pigeon

English: any map from three pigeons to two holes collides.

Formal core, decided by `decide +kernel`: for all `a b c : Fin 2`, `a = b ∨ a = c ∨ b = c`.

The function form `pigeon_fun` unpacks that disjunction at `f 0`, `f 1`, and `f 2`. It is the same statement, not a larger one. The swapped claim, two pigeons and three holes, is proved false and is not this theorem.

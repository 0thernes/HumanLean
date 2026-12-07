# Fidelity

The reduction on LTS main `50a77f850d5e25588c68a470ea0585ac77554e6d` states `H2` as: for all `k ≥ 1` and `d ≥ 2`, a `(2k)`-qudit state whose canonical cut matrices are maximally mixed on every `k`-subset that contains `0` is normalized and `IsAME`.

`TargetH2` in the right2solve bridge is that same proposition. The file is not a special case of AME(10, 6) itself. It is the general step the reduction names `H2`.

Fidelity of a compiled `OMA.solution` was not checked, because `tools/check.sh` was not run.

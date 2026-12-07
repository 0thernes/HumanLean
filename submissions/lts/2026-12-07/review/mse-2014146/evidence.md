# Evidence for mse-2014146

Pinned commit `50a77f850d5e25588c68a470ea0585ac77554e6d`.

The Math Stack Exchange question asks for a proof that Euclidean domains are UFDs without the axiom of choice. The formal main assumes excluded middle for every proposition, and the proof threads that hypothesis through the Euclidean argument. That hypothesis is part of the statement the kernel accepted.

- `statements/mse-2014146.lean` line 8: `without the axiom of choice`
  https://github.com/lefttosolve2/open-math-agents/blob/50a77f850d5e25588c68a470ea0585ac77554e6d/statements/mse-2014146.lean#L8
- `statements/mse-2014146.lean` line 16: `∀ p : Prop, p ∨ ¬p`
  https://github.com/lefttosolve2/open-math-agents/blob/50a77f850d5e25588c68a470ea0585ac77554e6d/statements/mse-2014146.lean#L16

Source: https://math.stackexchange.com/questions/2014146
Supersedes issue #221746. New form issue: not opened.

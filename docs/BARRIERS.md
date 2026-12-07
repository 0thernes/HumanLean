# Barriers

Relativization (Baker–Gill–Solovay), natural proofs (Razborov–Rudich), algebrization (Aaronson–Wigderson), and SETH-hardness are barriers for complexity separations. None of the claims in this repository is a P-versus-NP argument, a circuit lower bound, or a fine-grained reduction. They do not sidestep those barriers, because they do not enter the methods the barriers block. Saying "not applicable" is the whole of that defense. The URLs in the lexicon for those papers are agent-asserted.

The Collatz cycle bound has a different limitation, and it is not one of those four. The continued-fraction argument turns a verification limit `B` into a lower bound on the odd steps of a nontrivial positive cycle. It does not exclude divergent trajectories. It does not prove that every positive integer reaches 1. For each fixed `B` the bound is finite. There is no formalized theorem here that this method is incapable of proving Collatz; that incapability is a scope label, and the taxonomy class `barrier_theorem` stays open for that reason.

`hver` is not SETH. It is the statement that the map has been checked up to `2^71`. The conditional bound depends on it and is labeled conditional.

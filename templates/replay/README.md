# <claim-id>-replay

Independent replay of HumanLean claim `<claim-id>` with
[leanprover/comparator](https://github.com/leanprover/comparator). This
repository contains no proof. It pins the proof repository at commit
`<40-hex commit>` and checks that it proves the statement in `Challenge.lean`.

Layout after Kim Morrison's
[erdos-unit-distance-comparator](https://github.com/kim-em/erdos-unit-distance-comparator).
See HumanLean's `docs/REPLAY_STANDARD.md`.

## What to audit

Only `Challenge.lean`. If it says what the claim says, a successful run of
`./verify.sh` means the pinned library proves it using only `propext`,
`Quot.sound` and `Classical.choice`.

## Run it

    ./verify.sh

Expected final line: `Your solution is okay!`

## Not claimed

<Say plainly what is not proved: conditional hypotheses, scope limits,
the conjecture itself if this is a partial result.>

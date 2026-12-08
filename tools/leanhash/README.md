# leanhash: manifest hashes computed in Lean

`manifest-check` recomputes every SHA-256 in a `sha256sum`-format manifest
with Kim Morrison's [lean-crypto-hash](https://github.com/kim-em/lean-crypto-hash)
(Apache-2.0), a dependency-free pure-Lean implementation of SHA-2, pinned at
`4fa361c69f257a05c3203b065bbc65ef1cd63b03`. It is a Lake dependency, not
vendored code.

    cd tools/leanhash && lake build
    .lake/build/bin/manifest-check ../.. ../../MANIFEST.sha256

What this is: a second SHA-256 implementation, independent of coreutils and
Python's `hashlib`, run over every manifest line. `tools/check.sh` renders the
manifest with Python and checks it with Lean, so the two implementations must
agree on every file in the repository.

What this is not: a kernel proof. The digests are computed by compiled Lean
code, the same way `#eval` computes. No theorem states that a file hashes to a
given value. lean-crypto-hash itself has conformance tests against NIST vectors
and some proved lemmas about its streaming API, but no audit.

Toolchain: this sub-project pins **v4.33.1**, lean-crypto-hash's own series.
On HumanLean's v4.35.0 the dependency fails to build: it sets
`warningAsError = true`, and v4.35.0 deprecates `if_neg`
(`Crypto/SHA3/Helpers.lean:149`). No Mathlib is involved, so no fallback was
needed for that reason.

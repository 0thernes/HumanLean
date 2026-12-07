# Erratum on `ALEX_DISPROOF_LEXICON.txt`

This file is not part of Alex's text. `docs/source/ALEX_DISPROOF_LEXICON.txt` is his original file, byte-for-byte, sha256 `2ecd7a3e3056f52cecef02bba8cdd8d6e96adac4824dd97f28541ddc8c68eda8`. An earlier markdown copy differed only by blank lines and has been removed. Do not edit his file to "fix" it. The manifest line for this path is the authenticated source of the attack taxonomy.

## Flagged source error

In the lexicon's table cell for Disproof, the source says:

> Showing that 2⁵ + 1 = 33 is not prime, disproving Fermat's conjecture that all \(2^{2^n} + 1\) numbers are prime.

That sentence does not do what it says.

- `2^5 + 1 = 33 = 3 × 11`, so 33 is composite. That arithmetic is checked by `python3 -m humanlean fermat-note`.
- Fermat numbers are `2^(2^n) + 1`, not `2^n + 1`. `2^5 + 1` is not a Fermat number, so its compositeness does not touch the conjecture.
- The classical disproof of "every Fermat number is prime" is `F_5 = 2^32 + 1 = 4294967297 = 641 × 6700417`. The product was checked in this repository. The attribution of that factorization to Euler in 1732 is **agent-asserted**; it is not API-verified here.

Honesty label of the lexicon's historical and dictionary claims: **agent-asserted**, until a record in `docs/source/lexicon-urls.json` says otherwise. The URLs inside the lexicon are cited as he gave them. They were not fetched as an authentication pass for this commit.

This caught slip is the demo the note asked for: an erratum is a correction of a sourced mistake, and it is appended beside the text instead of silently rewriting it.

# Automation

Every push to `main`, and every manual run of the `release` workflow, does the following. A commit whose message contains `[skip ci]` does not start another run. The workflow's own stamp commit uses that marker.

1. `lake build` for the root, the bounty, and the Collatz development, which includes `VerifyAxioms.lean`.
2. `python3 -m humanlean check-banned` and `python3 -m unittest`.
3. `python3 -m humanlean ci-release`, which bumps the patch number in `VERSION`, runs `humanlean release` for every claim, requests OpenTimestamps and an RFC 3161 stamp (DigiCert, then FreeTSA), and requests a Software Heritage save.
4. `cosign sign-blob` with GitHub's OIDC token, then a commit of the stamps and manifests back to `main`.
5. A SLSA provenance attestation for the bundle archives.
6. A GitHub Release tagged `vX.Y.Z` from `VERSION`, created with `GITHUB_TOKEN`.
7. A try at the Pages API and a Pages deploy. If GitHub refuses, the rest of the run still stands.

A stamp, DOI, archive snapshot, or signature is real only when the run log says that step succeeded. A skipped Zenodo call is not a DOI. A Software Heritage request id is not a snapshot id. The snapshot id in `provenance/swhid.json` is one the archive returned; it covers revision `4941ec1c4503bfddfd996fb45a61999b1ac677f9`, not every later commit.

The same workflow has an `audit` job. On a push it runs after the release job. On Mondays at 16:00 UTC it runs without cutting a new release. It executes `python3 -m humanlean audit all`, rewrites the manifest, stamps it, and commits with `[skip ci]`. A failed clone is a finding in the report. The job does not open issues on other repositories. It does not download the formal-conjectures Mathlib cache; the typecheck sample checked in under `audits/lts/typecheck-sample/` is the one produced outside CI.

## Secrets

| Secret | Effect if set | If absent |
| --- | --- | --- |
| `ZENODO_TOKEN` | The workflow creates and publishes a Zenodo deposition and writes the returned DOI into `CITATION.cff`, `NOTICE`, and the paper. | No API mint. The GitHub Release can still mint a DOI if the Zenodo GitHub switch is on. That DOI is not claimed until it exists. |
| `ZENODO_SANDBOX_TOKEN` | A sandbox deposition only. Its DOI is written to `dist/zenodo-sandbox.json` and not into `CITATION.cff`. | No sandbox run. |
| `IA_S3_ACCESS` and `IA_S3_SECRET` | Authenticated Internet Archive Save Page Now. | That call is skipped. |

Set either the Zenodo switch or `ZENODO_TOKEN`, not both, or Zenodo may mint two DOIs.

## Required

- Zenodo, once: https://zenodo.org/account/settings/github/ or a `ZENODO_TOKEN` secret at https://github.com/0thernes/HumanLean/settings/secrets/actions
- GitHub Pages, only if a run says the Pages API failed: https://github.com/0thernes/HumanLean/settings/pages
- ORCID auto-update, one toggle: https://orcid.org/account

Preprint and review sites stay in `dist/submit/`. They are when you want, not required. Nothing there is uploaded by the workflow.

Optional and not required: a personal GPG or SSH key, a YubiKey, Keybase, did:web, DNSSEC, Arweave, Perma.cc, a ROR id, Wikidata, Code Ocean, and a Zenodo Community.

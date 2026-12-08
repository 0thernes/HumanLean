/-
Copyright 2026 Alexander Stephen Donahue. Apache-2.0 (see the repository LICENSE).
SHA-256 comes from Kim Morrison's lean-crypto-hash (Apache-2.0), pinned in lakefile.toml.
-/
module

import Crypto

/-!
# Manifest check in Lean

Reads a `sha256sum`-format manifest (`<64 hex>  <path>` per line), recomputes each
file's SHA-256 with `Crypto.Hash` from lean-crypto-hash, and compares.

This is compiled Lean code run by the Lean runtime. The digests are computed, not
kernel-checked: no theorem here says the bytes on disk hash to the listed value.
The point is an implementation of SHA-256 independent of coreutils and Python's
hashlib, so a manifest is now checked by two unrelated SHA-256 implementations.

Usage: `lake exe manifest-check <root-dir> <manifest> [more manifests]`.
Exit 0 when every listed file matches, 1 on any mismatch or missing file, 2 on bad usage.
-/

public section

def hashFile (path : System.FilePath) : IO String := do
  let h ← IO.FS.Handle.mk path .read
  let mut ctx := Crypto.Hash.Context.init .sha256
  repeat
    let chunk ← h.read 65536
    if chunk.isEmpty then break
    ctx := ctx.update chunk
  return ctx.finalizeHex

def parseLine (line : String) : Option (String × String) :=
  let line := line.trimAsciiEnd.toString
  if line.isEmpty then none
  else
    let digest := (line.take 64).toString
    let rest := (line.drop 64).toString
    -- sha256sum text mode uses two spaces; binary mode uses " *".
    let path := if rest.startsWith "  " then (rest.drop 2).toString
      else if rest.startsWith " *" then (rest.drop 2).toString else ""
    if digest.length == 64 && !path.isEmpty then some (digest.toLower, path) else none

def checkManifest (root manifest : System.FilePath) : IO (Nat × Nat × Nat) := do
  let text ← IO.FS.readFile manifest
  let mut ok := 0
  let mut bad := 0
  let mut missing := 0
  for line in text.splitOn "\n" do
    match parseLine line with
    | none => pure ()
    | some (expected, rel) =>
      let path := root / rel
      if ← path.pathExists then
        let actual ← hashFile path
        if actual == expected then ok := ok + 1
        else
          bad := bad + 1
          IO.eprintln s!"MISMATCH {rel}: manifest {expected} lean {actual}"
      else
        missing := missing + 1
        IO.eprintln s!"MISSING {rel}"
  return (ok, bad, missing)

def main (args : List String) : IO UInt32 := do
  match args with
  | root :: manifests@(_ :: _) =>
    let mut failed := false
    for m in manifests do
      let (ok, bad, missing) ← checkManifest root m
      IO.println s!"{m}: {ok} match, {bad} mismatch, {missing} missing (SHA-256 by lean-crypto-hash)"
      if bad + missing > 0 then failed := true
    return if failed then 1 else 0
  | _ =>
    IO.eprintln "usage: manifest-check <root-dir> <manifest> [more manifests]"
    return 2

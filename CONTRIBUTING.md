# Contributing

This repository is maintained by Arjun Garg (Agorail Labs).

## What is welcome

- **Reproduction reports** — rerun a note's reproduction steps and
  report the outcome, successful or not. A report that fails to
  reproduce a result is as valuable as one that succeeds; both are
  recorded. Include: the note ID and release version, your toolchain
  versions, the exact commands run, and the outputs obtained.
- **Corrections** — factual, citational, or attributional. See the
  correction policy in `EDITORIAL_POLICY.md`.
- **Prior-art pointers** — work that bounds, duplicates, or supersedes
  a claim in a note. Prior art is credited, never quietly absorbed.

## What a contribution must do

- Cite the exact note ID (e.g. AGRN-0001) and the version it addresses.
- Separate observed, reproduced, and reported results.
- Preserve attribution splits: a maintainer's fix is the maintainer's,
  even when the reporting research is the author's.
- Add no dependencies to `tools/` — the checker is Python-stdlib only.

## New notes

New notes receive the next sequential AGRN identifier from the
maintainer and enter the index only after the editorial checks in
`EDITORIAL_POLICY.md` are satisfied: every material numerical claim
must be reproducible from artifacts in the repository, with exact
commands, dependency pins and expected results recorded.

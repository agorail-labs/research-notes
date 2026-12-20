# Editorial and Correction Policy

## Claims discipline

1. **Observed / reproduced / reported are different words.** A result
   the author executed is *observed*; a result an independent party (or
   a separately written reproducer) re-derived is *reproduced*; a result
   known only from a statement (including the author's own public
   statements without preserved output) is *reported*. Notes must not
   promote a result from one category to another.
2. **Counts are recomputed, not remembered.** Any corpus figure in a
   note (documents, occurrences, distinct values) must be derivable
   from a preserved, hash-identified artifact included in this
   repository.
3. **Metrics are never merged.** Quantities measured differently are
   reported separately, with the instrument named.
4. **No implied incidents.** A parser-level demonstration on synthetic
   material supports claims about the software property demonstrated —
   never about production incidents, losses, or prevalence, unless
   incident evidence is itself the subject and is cited.
5. **Scope is part of the claim.** Every conclusion carries its pins,
   sizes, and exclusions. A null at one scale is not a null at another.

## Attribution splits

Where research led to an upstream change, the note states who did
what: discovery, demonstration, reporting, independent checking, and
implementation are credited separately and by name. A personal
contribution incorporated upstream is **not** adoption of Agorail Labs
software, and must never be phrased as such.

## Negative results

Negative and baseline-sufficient results are first-class notes in this
series when they are rigorous, non-obvious, and independently useful —
including when an instrument used in the study proved insensitive,
provided that insensitivity is disclosed and any claim that depended on
the instrument is withdrawn or narrowed.

## Correction policy

- **Errata (claim-affecting):** the note text is corrected, the change
  is recorded in a `## Corrections` section in the note with date and
  reason, and the `metadata.yaml` / `research-index.json` version
  fields are bumped. The superseded wording is quoted in the correction
  entry.
- **Clarifications (non-claim-affecting):** edited in place, recorded
  in the same corrections log with a one-line summary.
- **Retraction:** if a note's central claim fails reproduction, the
  note is marked `status: retracted` in the index, kept in place, and
  headed with the reason. Notes are never silently deleted.
- Corrections are applied by the maintainer; anyone may file one (see
  `CONTRIBUTING.md`).

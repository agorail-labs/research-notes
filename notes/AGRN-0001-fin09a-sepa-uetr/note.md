# When the Report Cannot Say Which Invoice Was Rejected: OrgnlUETR Preservation in a SEPA pain.002 Parser

**Identifier:** AGRN-0001
**Author:** Arjun Garg
**Affiliation:** Agorail Labs, independent research initiative
**ORCID:** 0009-0003-3474-0840
**Published:** 20 December 2026 · Version 1.0.0 · Agorail Research Notes (AGRN). DOI: [10.5281/zenodo.25453798](https://doi.org/10.5281/zenodo.25453798).
**Licence:** CC BY 4.0 (prose); Apache-2.0 (fixtures and example code) — see the repository LICENSING.md
**Subject software:** hupe1980/sepa (Rust), releases 0.10.0, 0.11.0 and 0.12.0

## Abstract

An application that keeps a roster of payment instructions and later receives a bank status report must route each rejected payment to the correct invoice. This note reports a minimal, reproducible case in which that routing is impossible from the parsed report alone. In hupe1980/sepa 0.10.0, two schema-valid pain.002 reports that differ only in the standard `OrgnlUETR` field parsed to identical results, so neither the roster nor the parsed object can distinguish which of two otherwise identical payments was rejected. The finding was reported upstream (hupe1980/sepa#1); the maintainer implemented a broader shared design, `TransactionRefs`, in release 0.11.0. Replaying the independent reproducer fixtures against 0.11.0 shows every identity-loss case in that set closed. A fresh three-version replay executed on 2026-12-20 (§4) additionally ran the original 66-document corpus against 0.10.0, 0.11.0 and 0.12.0 with per-transaction association checks: 0.10.0 preserved 0/313 UETRs, while 0.11.0 and 0.12.0 each preserved 313/313 with correct identifier-to-transaction association — the first preserved, fully documented replay of the original corpus on the fixed versions, including the corpus on 0.12.0. The contribution is the minimal-pair construction and its controls, not the field — UETR is a standard ISO 20022 identifier — and not the fix, which is the maintainer's design.

## 1. Motivation and practical relevance

Rejection handling is where payment automation meets accounting: a rejected instruction must be matched back to the obligation it was meant to settle before anyone re-issues, refunds, or writes it off. Libraries that parse ISO 20022 reports are the layer at which that matching either survives or is silently lost. A parser that drops a distinguishing field does not produce an error; it produces two records that look the same. Downstream code then matches by position, by amount, or not at all — none of which the standards sanction. A small, exact demonstration of one such loss, with a closed upstream outcome, is useful to anyone building reconciliation on top of parsed bank reports.

This note claims no production incident, no incorrect payment, no financial loss, and no prevalence for the report shape at its centre. It is a statement about what a parser must preserve, demonstrated on synthetic documents.

## 2. Prior work

UETR (Unique End-to-End Transaction Reference) is an ISO 20022 UUIDv4 reference carried across the payment chain; in pain.002 it appears as `TxInfAndSts/OrgnlUETR [0..1]`. No novelty is claimed for the field. Within the library itself, sepa 0.6.0 had already added preservation of a sibling reference, `original_instruction_id` (`OrgnlInstrId`), establishing that sibling references were in scope by the maintainer's own precedent.

Before the issue was filed, a search of the hupe1980/sepa repository found **zero issues and zero pull requests at all** — open or closed, on any topic. Within that search scope, there was no pending equivalent fix and no competing report to duplicate; this statement covers the searches of that repository and of the profile and schema sources cited here, and no broader prior-art claim is made.

Banking profiles differ on which references they mandate — CGI-MP requires EndToEndId at transaction level, and Erste Hungary's profile makes `OrgnlEndToEndId` mandatory — which is precisely why a parser should preserve what the report actually carries rather than assume a profile.

## 3. Methodology

The research question was: *can an application identify the rejected invoice using its roster and the public parsed object alone?* The method is a minimal pair plus controls, all on synthetic XML against the released crate (0.10.0, pinned by crates.io checksum).

- **Minimal pair:** two schema-valid pain.002 reports differing only in `OrgnlUETR`, over an otherwise identical two-invoice roster.
- **Original corpus (kept separate from the minimal pair):** the original run parsed **66 synthetic XML documents in total** across all of its cases. Those 66 documents contain **313 `<OrgnlUETR>` occurrences** and **100 distinct UETR values** (recounted from the preserved fixtures; the corpus is included in this repository under `corpus66/` with a SHA256SUMS manifest, and the original corpus archive SHA-256 is `eafe36f82ea1de01e630a4e3cbe3b7219065e62dcb59bb5264da6e3e3c852438`; see `fixtures/README.md` in this note's directory). 313 is an occurrence count, not a distinct-value count.
- **Permutation control:** the 24 permutations of **UETR-to-status assignments** — four UETRs assigned to the four statuses ACSC, RJCT, PDNG and ACSP in every possible way.
- **Roster-swap control:** a 100-payment roster in which the rejected entry is swapped.
- **Independent reproducer:** a second, independently written reproducer — different roster, different UUIDs, 8 generated fixtures — replayed the original evidence package end to end and agreed on every comparable row.
- **Post-fix replay (0.11.0):** the independent reproducer's 8 fixtures, copied byte-identically, run against 0.11.0 (see §4 for exactly what this replay does and does not cover).

## 4. Findings

In 0.10.0 the minimal pair parses identically: the distinguishing field is lost at the documented interface, so the disproof is constructive — in one of the two worlds, any roster-based routing must be wrong, and positional matching has no ordering guarantee to rest on. The 24 permutations of UETR-to-status assignments collapse to one distinct parsed result; the 100-payment roster swap is likewise indistinguishable.

The issue was filed as hupe1980/sepa#1 on 19 December 2026 and closed as completed the same day (filed 2026-12-19T14:08:50Z, closed 2026-12-19T19:04:35Z, an interval of 4h 55m 45s).

**The fix is the maintainer's, not the author's.** hupe1980 implemented a broader shared `TransactionRefs` structure — nine keys, conflict-aware matching (`Matched` / `Conflict` / `Unrelated`), the UETR exposed as `refs.uetr` — across pain.002 and camt.052/053/054/029 in commit `49d6379a2c01efc1b9d0353ea949dfd101cc2cbc`, released as 0.11.0, with a permanent regression test (`orgnl_uetr_distinguishes_otherwise_identical_reports`) and a changelog entry "Reported in #1". The author's proposed single optional field, `original_uetr`, was **not** adopted as such.

**0.11.0 replay — stated exactly.** Replaying the **independent reproducer fixtures** (8 files, generated by that reproducer and copied byte-identically into the replay tree) against 0.11.0 shows every identity-loss case **in that set** closed: the minimal pair is distinct, the 24 permutations give 24 distinct results, the roster swap is distinguishable, and the negative control is unchanged. This replay did **not** re-run the original 66-fixture corpus through the parser.

**Original corpus on the fixed versions — historical report and preserved replay.** The author first reported the result for the original corpus in a public comment on issue #1 (comment 7879174605, 2026-12-20), stating that he had rerun the original 66 documents against 0.11.0 and 0.12.0 with all 313 UETRs preserved. That historical report is distinct from the fresh, preserved three-version execution recorded in the next subsection, which covers the original corpus on all three versions with per-transaction association checks and preserved outputs. The 313 figure is also recomputed directly from the preserved input fixtures (§3).

**0.12.0 — source-level observations.** Independent of any replay, the following are established: (a) the regression test is still present at the 0.12.0 head (`011fa561e0f96986abae256bd3b9887fba82b99a`); (b) the 0.12.0 changelog and the v0.11.0...v0.12.0 compare show **no UETR, reader, `refs`, or pain.002 change at all** — the release contains builder read-back getters, a `with_`-prefix setter rename, documentation, and a serde_json dev-dependency floor, and the compare states emitted XML is byte-identical. That is a changelog-and-compare determination, not a line-by-line diff audit of the parser source between the tags. The preservation result for 0.12.0 itself rests on the fresh, preserved replay recorded in the next subsection.

### Fresh three-version replay — 2026-12-20

On 2026-12-20, a fresh three-version replay — the **first preserved, fully documented replay** of the original corpus — was executed in a disposable environment. It is distinct from (a) the historical original run (0.10.0), (b) the independent reproducer (0.10.0), (c) the preserved 2026-12-20 replay of the 8-fixture reproducer set against 0.11.0, and (d) the author's earlier public comment on issue #1 (7879174605), which reported an earlier rerun of the original corpus on the fixed versions. No upstream contact was made beyond crates.io downloads.

**Corpus integrity, verified before processing.** The original corpus archive SHA-256 `eafe36f82ea1de01e630a4e3cbe3b7219065e62dcb59bb5264da6e3e3c852438` matches the preservation record kept with the original research; its internal SHA256SUMS verified with all entries OK. Ground truth was extracted from the XML inputs (Python stdlib): 66 documents, 313 `<OrgnlUETR>` occurrences, 100 distinct values, 342 transaction rows (29 rows carry no UETR). The independent reproducer 8-fixture set was replayed as a **separate** evidence set (8 documents, 210 occurrences, 101 distinct values, 211 transaction rows), byte-identical to the preserved reproducer fixtures.

**Method.** A new Rust harness (one source, three crates pinned `sepa =0.10.0 / =0.11.0 / =0.12.0`, `features=["serde"]`; cargo/rustc 1.100.1) parsed each fixture and checked association **per transaction**: the parsed transaction at index *i* must carry exactly the UETR the XML assigns to transaction *i* — not merely matching aggregate counts. Exact commands, lockfiles, crate checksums (0.10.0 `ab945438…`, 0.11.0 `80e96e45…`, 0.12.0 `6b2a9141…`), raw per-transaction outputs and comparison reports are included in this repository under `replay/` (harness crates, ground-truth tooling, exact commands and expected comparison outputs).

**Results — original 66-document corpus (313 occurrences, 100 distinct):**

| Version | Preserved | Missing | Altered | Association correct | Distinct parsed documents (of 66) | 24-permutation set distinct |
|---|---|---|---|---|---|---|
| 0.10.0 | 0 / 313 | 313 | 0 | 0 / 313 | 27 | 1 |
| 0.11.0 | 313 / 313 | 0 | 0 | 313 / 313 | 63 | 24 |
| 0.12.0 | 313 / 313 | 0 | 0 | 313 / 313 | 63 | 24 |

The remaining 0.11.0/0.12.0 "collisions" (66 → 63 distinct parsed documents) are only `none1–none4.xml`, which are byte-identical duplicate input files — identical inputs, not a parser collision. End-to-end references were preserved 6/6 in all versions (control that the harness reads the right transactions).

**Results — independent reproducer 8-fixture set (kept separate):** 0.10.0 preserved 0/210 with the minimal pair identical; 0.11.0 and 0.12.0 each preserved 210/210 with association 210/210 and the minimal pair distinct — matching the preserved 2026-12-20 0.11.0 replay results for this set exactly.

**Negative control.** Fixtures with no references parse identically in all three versions, gain no UETR (0 unexpected values on all 29 no-UETR corpus rows and the 1 no-UETR reproducer row), and are unchanged by the fix — the negative control behaves as expected in every version.

**Summary of the fresh replay.** The fresh, preserved replay confirms the preservation behaviour across all three versions: 0.10.0 preserves 0/313 UETRs, while 0.11.0 and 0.12.0 each preserve 313/313, with identifier-to-transaction association verified per transaction rather than by aggregate counts alone. The negative controls are unchanged in every version — documents without references gain no UETR — and the reproducer set results match the earlier preserved replay of that set exactly.

**Minimal example — executed.** Both crates in `example/` were executed in the same disposable environment: the 0.10.0 output (`uetr=<not exposed by sepa 0.10.0>`, `parsed documents identical: true`) and the 0.11.0 output (each fixture's own UETR exposed as `refs.uetr`, `identical: false`) match `example/EXAMPLE_SPEC.md` §3 and §4 line-for-line.

**Limitations of this replay.** Association is checked by flattened document order (the parser preserves transaction order in these fixtures; parsed transaction counts matched ground truth 342/342 and 211/211 in all versions). Document distinctness uses a deterministic FNV-1a hash of the serde serialisation — adequate for collision grouping, not a cryptographic digest; SHA-256 manifests cover the inputs. Statuses and references beyond UETR/E2E/instruction were extracted but not independently adjudicated.

## 5. Reproduction instructions

A minimal, self-contained developer example accompanies this note in `example/` (two pinned crates, two fixtures, expected outputs). Full steps are in this note's `reproduction.md`. In outline:

1. In `example/v0.10.0/`, run the pinned 0.10.0 crate against `example/fixtures/report_alpha.xml` and `report_beta.xml`; the parsed documents are identical and no UETR is exposed.
2. In `example/v0.11.0/`, run the pinned 0.11.0 crate against the same fixtures; each result exposes its own UETR as `refs.uetr` and the parsed documents differ.
3. For the full controls, use the 8 reproducer fixtures in `fixtures/` (minimal pair, mixed pair, permutation representative, 100-payment rosters, accept stress) and the counts in §3–§4.

**Verification status:** the example code in `example/` was executed on 2026-12-20 in a disposable environment, and both crates' outputs match `example/EXAMPLE_SPEC.md` §3/§4 line-for-line (§4, fresh replay subsection). The underlying research results were reproduced by the independent reproducer (0.10.0), in the preserved 2026-12-20 replay (0.11.0, reproducer set), and in the fresh three-version replay of the original corpus (0.10.0 / 0.11.0 / 0.12.0).

No bank data, credentials, or production system is involved; all fixtures are synthetic XML. Building the example requires a one-time crates.io fetch.

## 6. Limitations

The UETR-only row at the centre of the minimal pair is **schema-permitted, not observed bank practice**: all references in the relevant pain.002 type are optional, no at-least-one rule exists in the schema, and no official example of a UETR-only row was found. Some profiles (e.g. LHV) permit the shape; CGI-MP and Erste profiles are counter-profiles that mandate other references. The claim is therefore about what a parser must preserve, not about how often banks emit such rows. No deployment impact, incorrect payment execution, financial loss, or prevalence is claimed. A separate documentation point concerning `is_fully_accepted()` was identified during the original investigation and is deliberately not bundled into this note. Results are pinned to the named releases. The 0.12.0 preservation statement now rests on the fresh replay in §4; the separate changelog-and-compare determination in §4 remains a changelog-level statement, not a line-by-line source diff audit, and the fresh replay's own limitations are stated with it.

## 7. Attribution

- **Arjun Garg** — discovery, experimental demonstration, independent reproduction, upstream reporting (issue #1), and independent regression checks (the 0.11.0 reproducer-fixture replay, the 313-occurrence recomputation, and the fresh three-version replay of 2026-12-20).
- **Upstream maintainer (hupe1980)** — implementation of the fix: the broader shared `TransactionRefs` design, the conflict-aware matcher, the camt.052/053/054/029 extensions, and the permanent regression test.

A personal upstream contribution incorporated by a maintainer is not adoption of Agorail Labs software, and this note does not describe it as such.

## 8. References

- ISO 20022, pain.002.001.10 (Customer Payment Status Report), `TxInfAndSts/OrgnlUETR`.
- hupe1980/sepa, issue #1: https://github.com/hupe1980/sepa/issues/1
- hupe1980/sepa, fix commit 49d6379a2c01efc1b9d0353ea949dfd101cc2cbc: https://github.com/hupe1980/sepa/commit/49d6379a2c01efc1b9d0353ea949dfd101cc2cbc
- hupe1980/sepa, releases (0.10.0, 0.11.0, 0.12.0): https://github.com/hupe1980/sepa/releases
- hupe1980/sepa, CHANGELOG at 0.12.0 head 011fa561e0f96986abae256bd3b9887fba82b99a: https://github.com/hupe1980/sepa/blob/011fa561e0f96986abae256bd3b9887fba82b99a/CHANGELOG.md
- hupe1980/sepa, compare v0.11.0...v0.12.0: https://github.com/hupe1980/sepa/compare/v0.11.0...v0.12.0
- Garg, A. Original research record, Agorail Labs, December 2026. The 66-document corpus and the three-version replay tooling are included in this repository (`corpus66/`, `replay/`); the original corpus archive SHA-256 is `eafe36f82ea1de01e630a4e3cbe3b7219065e62dcb59bb5264da6e3e3c852438`.

## Citation metadata

```bibtex
@misc{garg2026agrn0001,
  author       = {Garg, Arjun},
  title        = {When the Report Cannot Say Which Invoice Was Rejected:
                  OrgnlUETR Preservation in a SEPA pain.002 Parser},
  year         = {2026},
  publisher    = {Agorail Labs},
  note         = {Agorail Research Notes (AGRN), AGRN-0001, v1.0.0, 20 December 2026.
                  ORCID: 0009-0003-3474-0840.
                  Upstream issue: hupe1980/sepa#1; fix in sepa 0.11.0 by the maintainer.}
}
```

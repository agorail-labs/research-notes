# Agorail Research Notes (AGRN)

**v1.0.0 — published 20 December 2026**

Agorail Research Notes is a series of independently useful, reproducible
technical research notes published by **Agorail Labs**, an independent
open-source research initiative on the reliability, authorization and
auditability of software systems. The series includes positive results,
negative results, and upstream engineering case studies. Every note is
self-contained: its claims can be checked from the artifacts in this
repository alone.

**Author:** Arjun Garg — Agorail Labs
**ORCID:** [0009-0003-3474-0840](https://orcid.org/0009-0003-3474-0840)

## Notes in this release

| ID | Title | Type |
|---|---|---|
| AGRN-0001 | [When the Report Cannot Say Which Invoice Was Rejected: OrgnlUETR Preservation in a SEPA pain.002 Parser](notes/AGRN-0001-fin09a-sepa-uetr/note.md) [![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25453798.svg)](https://doi.org/10.5281/zenodo.25453798) | Upstream engineering case study |

## Reproducing a note

Each note directory carries its own `reproduction.md` with exact
commands, dependency pins and expected results. For AGRN-0001 the
repository includes everything needed: the original 66-document
synthetic corpus (`corpus66/`), the 8-fixture minimal reproducer set
(`fixtures/`), a minimal two-version developer example (`example/`), and
the three-version replay harness (`replay/`). No private artifacts are
required.

A dependency-light consistency checker (Python standard library only)
verifies internal links, metadata, fixture presence and the research
index:

```sh
python3 tools/check_archive.py
```

## Citation

Cite the individual note you use (see its `metadata.yaml` and the
BibTeX entry in its `note.md`). `CITATION.cff` and `CITATION.bib` cite
this repository as a whole. AGRN-0001, the note in this release, is archived on Zenodo: DOI [10.5281/zenodo.25453798](https://doi.org/10.5281/zenodo.25453798). The DOI identifies AGRN-0001, not the series as a whole. Accordingly, `CITATION.cff` carries no repository-level DOI; its `preferred-citation` points at AGRN-0001 while that is the only published note, so GitHub's citation panel cites the note. When a second note is published, that choice must be reconsidered in that release's metadata commit — either remove `preferred-citation` (series cited as a whole, notes cited individually) or repoint it deliberately; it must not keep pointing at AGRN-0001 by default.

## Licensing

- Original research prose: **CC BY 4.0** (`LICENSE-CC-BY-4.0.txt`)
- Original software, tooling and fixtures: **Apache-2.0**
  (`LICENSE-APACHE-2.0.txt`)
- Third-party software discussed or used as a dependency is **not**
  redistributed here; see `NOTICE.md`.

The full mapping is in `LICENSING.md`.

## Contributing and editorial policy

Corrections and reproduction reports are welcome — see
`CONTRIBUTING.md` and the claims, attribution and correction rules in
`EDITORIAL_POLICY.md`.

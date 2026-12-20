# Reproduction — AGRN-0001 (OrgnlUETR Preservation in a SEPA pain.002 Parser)

Everything needed to reproduce every material numerical claim in
AGRN-0001 is in this repository. No private artifacts are required.
All documents are synthetic XML; no bank data, credentials, or
production system is involved. Building the Rust crates requires a
one-time crates.io fetch. Reference toolchain: cargo/rustc 1.100.1.

## What is reproduced, and by what

| Claim | Reproduced by | Expected result |
|---|---|---|
| Corpus size: 66 documents, 313 `<OrgnlUETR>` occurrences, 100 distinct values | Recount from `corpus66/` (§1) | 66 / 313 / 100 |
| 0.10.0 minimal pair parses identically | Minimal example, `example/v0.10.0/` (§2) | `parsed documents identical: true`, UETR not exposed |
| 0.11.0 minimal pair distinct, UETR exposed per document | Minimal example, `example/v0.11.0/` (§2) | `refs.uetr` differs per fixture, `identical: false` |
| Corpus on 0.10.0: 0/313 preserved, association 0/313 | Three-version replay, `replay/` (§3) | Matches `replay/expected/comparison_summary.json` |
| Corpus on 0.11.0: 313/313 preserved, association 313/313 | Three-version replay, `replay/` (§3) | Matches `replay/expected/comparison_summary.json` |
| Corpus on 0.12.0: 313/313 preserved, association 313/313 | Three-version replay, `replay/` (§3) | Matches `replay/expected/comparison_summary.json` |
| 8-fixture set: 0/210 on 0.10.0; 210/210 on 0.11.0 and 0.12.0 | Three-version replay over `fixtures/` (§3) | Matches `replay/expected/comparison_summary.json` |
| Negative control: no-UETR documents unchanged, gain no UETR | Three-version replay (§3) | 0 unexpected UETRs on all no-UETR rows, all versions |

## 1. Corpus counts

Verify integrity first, then recount (Python standard library only):

```sh
cd corpus66
sha256sum -c SHA256SUMS
cd ..
python3 - <<'EOF'
import xml.etree.ElementTree as ET, glob
NS = {'x': 'urn:iso:std:iso:20022:tech:xsd:pain.002.001.10'}
docs, occ, vals = 0, 0, set()
for p in sorted(glob.glob('corpus66/*.xml')):
    docs += 1
    for el in ET.parse(p).getroot().iter('{urn:iso:std:iso:20022:tech:xsd:pain.002.001.10}OrgnlUETR'):
        occ += 1; vals.add(el.text)
print(docs, occ, len(vals))   # expected: 66 313 100
EOF
```

313 is an occurrence count, not a distinct-value count (distinct = 100).

## 2. Minimal example

```sh
cd example/v0.10.0
cargo run --release -- ../fixtures/report_alpha.xml ../fixtures/report_beta.xml
cd ../v0.11.0
cargo run --release -- ../fixtures/report_alpha.xml ../fixtures/report_beta.xml
```

Compare line-for-line with `example/EXAMPLE_SPEC.md` §3 (0.10.0: UETR
not exposed, documents identical) and §4 (0.11.0: `refs.uetr` differs
per fixture, documents not identical). Pins are exact: sepa `=0.10.0`
(crates.io checksum `ab945438b490db91e96430ca26c3ab5957ba8008d339d27f3bcc2c5f870832bf`)
and `=0.11.0` (checksum `80e96e45fd3687f78a14ecdc8ab64633e55b37c25ab0e58b8b0e728d36198c1c`);
both are recorded in the crates' `Cargo.lock` files.

## 3. Three-version replay

Full commands are in `replay/COMMANDS.md`. In outline:

1. Extract ground truth from the XML inputs with
   `replay/ground_truth.py` (stdlib ElementTree): per transaction, the
   UETR the XML assigns to that transaction. Expected ground truth is
   preserved in `replay/ground_truth/` (corpus: 66 documents, 313
   occurrences, 100 distinct values, 342 transaction rows; reproducer
   set: 8 documents, 210 occurrences, 101 distinct values, 211 rows).
2. For each version (0.10.0 / 0.11.0 / 0.12.0), build the harness crate
   in `replay/crates/v<version>/` (pinned `sepa =<version>`,
   `features=["serde"]`; crates.io checksums 0.10.0 `ab945438…`,
   0.11.0 `80e96e45…`, 0.12.0 `6b2a9141…`, as recorded in each
   `Cargo.lock`) and run it over both sets (`corpus66/`, `fixtures/`),
   recording per-transaction parsed UETRs and per-document hashes.
3. Compare with `replay/compare.py`: the parsed transaction at index
   *i* must carry exactly the UETR the XML assigns to transaction *i*
   (association, not just aggregate counts). Expected outcome: the
   tables in the note §4 and `replay/expected/comparison_summary.json`.
   On 0.11.0/0.12.0 the only remaining document-hash collisions in the
   corpus are the byte-identical duplicate inputs `none1–none4.xml`.

## 4. Fixture sets — do not merge the counts

- `corpus66/` — the original 66-document corpus: 313 occurrences, 100
  distinct values.
- `fixtures/` — the independent reproducer set: 8 documents, 210
  occurrences, 101 distinct values. It supports the minimal pair, mixed
  pair, permutation representative and 100-payment roster controls
  described in the note.

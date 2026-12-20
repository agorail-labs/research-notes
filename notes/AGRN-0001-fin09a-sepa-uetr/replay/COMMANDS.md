# Exact commands — three-version replay (executed 2026-12-20)

Run from the note directory (`notes/AGRN-0001-fin09a-sepa-uetr/`).
Toolchain: cargo/rustc 1.100.1; environment Linux x86_64. A one-time
crates.io fetch is required at build time.

```sh
# 0. Verify corpus integrity before processing
(cd corpus66 && sha256sum -c SHA256SUMS)

# 1. Ground truth from the XML inputs (Python standard library only)
#    Writes replay/ground_truth/{corpus66,fixtures8}_ground_truth.csv
#    Expected printout: corpus66 66 313 100 txrows 342
#                       fixtures8 8 210 101 txrows 211
python3 replay/ground_truth.py

# 2. Build and run the harness for each pinned sepa version, over both
#    sets. The binary takes <fixture-dir> <parsed.csv> <dochash.csv>;
#    the output filenames keep the set labels corpus66 / fixtures8 that
#    compare.py expects.
mkdir -p replay/raw
for v in 0.10.0 0.11.0 0.12.0; do
  (cd replay/crates/v$v && cargo build --release)
  replay/crates/v$v/target/release/fin09a-three-version-replay corpus66 \
      replay/raw/parsed_corpus66_v$v.csv replay/raw/dochash_corpus66_v$v.csv
  replay/crates/v$v/target/release/fin09a-three-version-replay fixtures \
      replay/raw/parsed_fixtures8_v$v.csv replay/raw/dochash_fixtures8_v$v.csv
done

# 3. Per-transaction association comparison and collision grouping
#    (run from replay/, where compare.py resolves its relative paths)
(cd replay && python3 compare.py)
#    Compare the printed summary and comparison_summary.json against
#    replay/expected/comparison_summary.json.
```

The harness binary takes a fixture directory path and two output CSV
paths; see `crates/v0.10.0/src/main.rs` (the source is identical in all
three crates — only the `sepa` pin differs).

Expected headline results (full detail in the note, §4):

| Set | Version | Preserved | Association correct |
|---|---|---|---|
| corpus66 (313 occurrences) | 0.10.0 | 0 / 313 | 0 / 313 |
| corpus66 | 0.11.0 | 313 / 313 | 313 / 313 |
| corpus66 | 0.12.0 | 313 / 313 | 313 / 313 |
| fixtures8 (210 occurrences) | 0.10.0 | 0 / 210 | 0 / 210 |
| fixtures8 | 0.11.0 | 210 / 210 | 210 / 210 |
| fixtures8 | 0.12.0 | 210 / 210 | 210 / 210 |

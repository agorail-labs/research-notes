# Three-version replay — AGRN-0001

Harness and tooling for the fresh three-version replay executed on
2026-12-20 and reported in the note (§4, "Fresh three-version
replay"). One harness source, built as three crates pinned to
`sepa =0.10.0`, `=0.11.0` and `=0.12.0` (`features=["serde"]`), parses
each fixture and checks, per transaction, that the parsed transaction
carries exactly the UETR the XML assigns to that transaction.

## Contents

| Path | Contents |
|---|---|
| `COMMANDS.md` | Exact commands used for the 2026-12-20 run |
| `crates/v0.10.0/`, `crates/v0.11.0/`, `crates/v0.12.0/` | Harness crates (source, `Cargo.toml`, `Cargo.lock`) |
| `ground_truth.py` | Stdlib-Python ground-truth extraction from the XML inputs |
| `compare.py` | Per-transaction association comparison and collision grouping |
| `ground_truth/` | Expected ground-truth CSVs (corpus66 and the 8-fixture set) |
| `expected/comparison_summary.json` | Expected summary statistics of the 2026-12-20 run |
| `expected/collision_groups.json` | Expected document-collision groups per version |

## Dependency pins

| sepa version | crates.io checksum (from `Cargo.lock`) |
|---|---|
| 0.10.0 | `ab945438b490db91e96430ca26c3ab5957ba8008d339d27f3bcc2c5f870832bf` |
| 0.11.0 | `80e96e45fd3687f78a14ecdc8ab64633e55b37c25ab0e58b8b0e728d36198c1c` |
| 0.12.0 | `6b2a9141fdfbdbe8334e4b05b77439759fa7e07aa2abaf03b9d4a48267c7173d` |

Reference toolchain for the recorded run: cargo/rustc 1.100.1,
Linux x86_64. The harness writes its per-transaction CSV outputs to a
`raw/` directory (created by the commands in `COMMANDS.md`); build
artifacts (`target/`) are not part of this repository.

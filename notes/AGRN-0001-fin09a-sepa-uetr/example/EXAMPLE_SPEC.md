# AGRN-0001 — Minimal developer example: specification

**Status:** Written for this note and **executed on 2026-12-20** in a
disposable environment; both crates' outputs match §3/§4 line-for-line.
Fixtures are copied byte-identically from the independent reproducer set
(the same documents as `../fixtures/min_pair_alpha.xml` /
`min_pair_beta.xml`); a `diff` of the two example fixtures shows exactly
one differing line — the `OrgnlUETR` value.

## 1. Purpose

Show, in the smallest possible program, that:

- **sepa 0.10.0**: two schema-valid pain.002.001.10 status reports that differ
  *only* in `OrgnlUETR` parse to identical results — the parsed object cannot
  say which of two invoices was rejected.
- **sepa 0.11.0**: the same two reports parse to different results, and each
  result exposes its own UETR as `tx.refs.uetr`, identifying the invoice.

No bank data, credentials, network access (beyond the one-time crates.io
fetch at build time), or production system is involved. This demonstrates a
parser-interface property on synthetic XML; it does **not** show a production
incident, a financial loss, or how often banks emit UETR-only rows (that
shape is schema-permitted and profile-plausible, not observed practice —
see the note, §6).

## 2. Layout

```
example/
  EXAMPLE_SPEC.md          (this file)
  fixtures/
    report_alpha.xml       # RJCT row, OrgnlUETR 3f6b8f2e-… (INV-ALPHA)
    report_beta.xml        # identical except OrgnlUETR a1b2c3d4-… (INV-BETA)
  v0.10.0/
    Cargo.toml             # sepa = "=0.10.0", features = ["serde"]
    src/main.rs
  v0.11.0/
    Cargo.toml             # sepa = "=0.11.0", features = ["serde"]
    src/main.rs
```

Two separate crates are used because the 0.11.0 API is not source-compatible
for this access pattern: 0.10.0's `TransactionStatus` has no UETR field at
all, while 0.11.0 exposes it as `tx.refs.uetr` (and moves the sibling fields
to `tx.refs.end_to_end_id` / `tx.refs.instruction_id`). Each `main.rs` is
written against its own pinned version only.

Version pins (exact, from the Cargo.lock files in this directory):

| Crate | Pin | crates.io checksum |
|---|---|---|
| sepa 0.10.0 | `=0.10.0` | `ab945438b490db91e96430ca26c3ab5957ba8008d339d27f3bcc2c5f870832bf` |
| sepa 0.11.0 | `=0.11.0` | `80e96e45fd3687f78a14ecdc8ab64633e55b37c25ab0e58b8b0e728d36198c1c` |

Both programs: read the two fixture files (paths as command-line arguments,
defaulting to `../fixtures/report_alpha.xml` / `report_beta.xml`), parse
each with the public `sepa::parse_pain002`, serialize each parsed document
with `serde_json`, compare, and print the transaction's UETR as exposed by
that version (`not exposed` is a literal printed by the 0.10.0 program,
which has no field to read — that absence *is* the finding).

## 3. Expected output — v0.10.0 (verified by execution, 2026-12-20)

```
alpha: uetr=<not exposed by sepa 0.10.0> rejected_rows=1
beta:  uetr=<not exposed by sepa 0.10.0> rejected_rows=1
parsed documents identical: true
```

Basis: the independent reproducer's preserved results on 0.10.0 — "MIN-PAIR uetr-only:
parsed identical serde=true debug=true; rejected_rows 1 vs 1", public fields
`original_end_to_end_id=None original_instruction_id=None status=Some(Rjct)`.

## 4. Expected output — v0.11.0 (verified by execution, 2026-12-20)

```
alpha: uetr=Some("3f6b8f2e-7c4a-4d1b-9e2a-5c8d0a1b2c3d") rejected_rows=1
beta:  uetr=Some("a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d") rejected_rows=1
parsed documents identical: false
```

Basis: the preserved 0.11.0 replay results — "parsed identical
serde=false debug=false", `refs.uetr=Some("3f6b8f2e-…")` (alpha) /
`Some("a1b2c3d4-…")` (beta), using byte-identical fixtures and the same
UUIDs, so these exact strings are the expected values.

## 5. Verification steps

```sh
cd v0.10.0 && cargo run --release -- ../fixtures/report_alpha.xml ../fixtures/report_beta.xml
cd ../v0.11.0 && cargo run --release -- ../fixtures/report_alpha.xml ../fixtures/report_beta.xml
```

Check each output line-for-line against §3 / §4. Toolchain used by the
original research: cargo/rustc 1.100.1. If either output differs, the
example — not the research record — should be treated as suspect first:
the underlying results were independently reproduced by the
independent reproducer (0.10.0) and in the 2026-12-20 replay (0.11.0).

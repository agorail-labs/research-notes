#!/usr/bin/env python3
"""Agorail Research Notes (AGRN) consistency checker — Python stdlib only.

Checks, from the repository root (the parent of tools/):
  1. Internal Markdown links resolve to existing files.
  2. Every notes/*/metadata.yaml exists and carries the required fields
     (id, title, author, orcid, status, type) — minimal line parser.
  3. Fixture/example/replay files referenced by the notes exist:
     - each notes/*/fixtures/ directory, if present, is non-empty;
     - for AGRN-0001, the example spec, both example fixtures and both
       pinned crates' Cargo.toml + src/main.rs exist;
     - the corpus66 directory holds exactly 66 XML documents and its
       SHA256SUMS manifest verifies;
     - the replay harness crates (v0.10.0/v0.11.0/v0.12.0) exist with
       Cargo.toml, Cargo.lock and src/main.rs.
  4. research-index.json parses and every note path it lists exists.
Prints a summary and exits non-zero on any failure.
"""
import hashlib, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REQUIRED = ["id", "title", "author", "orcid", "status", "type"]
NOTE = ROOT / "notes" / "AGRN-0001-fin09a-sepa-uetr"
failures, checked = [], 0

# 1. Markdown links
link_re = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
for md in sorted(ROOT.rglob("*.md")):
    for target in link_re.findall(md.read_text(encoding="utf-8", errors="replace")):
        target = target.strip()
        if not target or target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        path = target.split("#", 1)[0]
        if not path:
            continue
        checked += 1
        if not (md.parent / path).resolve().exists():
            failures.append(f"LINK {md.relative_to(ROOT)} -> {target}")

# 2. metadata.yaml required fields
notes = sorted((ROOT / "notes").glob("*/metadata.yaml"))
if not notes:
    failures.append("META no notes/*/metadata.yaml found")
for meta in notes:
    text = meta.read_text(encoding="utf-8")
    keys = {ln.split(":", 1)[0].strip() for ln in text.splitlines()
            if ln and not ln[0].isspace() and ":" in ln}
    checked += 1
    for field in REQUIRED:
        if field not in keys:
            failures.append(f"META {meta.relative_to(ROOT)} missing field: {field}")

# 3a. Fixtures presence
for fixdir in sorted((ROOT / "notes").glob("*/fixtures")):
    files = [f for f in fixdir.rglob("*") if f.is_file() and f.name != "README.md"]
    checked += 1
    if not files:
        failures.append(f"FIXTURES empty: {fixdir.relative_to(ROOT)}")

# 3b. Example presence
fin = NOTE / "example"
for rel in ["EXAMPLE_SPEC.md", "fixtures/report_alpha.xml", "fixtures/report_beta.xml",
            "v0.10.0/Cargo.toml", "v0.10.0/src/main.rs",
            "v0.11.0/Cargo.toml", "v0.11.0/src/main.rs"]:
    checked += 1
    if not (fin / rel).exists():
        failures.append(f"EXAMPLE missing: example/{rel}")

# 3c. Corpus66 count + SHA256SUMS verification
corpus = NOTE / "corpus66"
xmls = sorted(corpus.glob("*.xml"))
checked += 1
if len(xmls) != 66:
    failures.append(f"CORPUS expected 66 XML documents, found {len(xmls)}")
sums_file = corpus / "SHA256SUMS"
if not sums_file.exists():
    failures.append("CORPUS SHA256SUMS missing")
else:
    for line in sums_file.read_text().splitlines():
        if not line.strip():
            continue
        digest, _, name = line.partition("  ")
        name = name.strip().lstrip("*")
        checked += 1
        p = corpus / name
        if not p.exists():
            failures.append(f"CORPUS listed file missing: {name}")
        elif hashlib.sha256(p.read_bytes()).hexdigest() != digest.strip():
            failures.append(f"CORPUS checksum mismatch: {name}")

# 3d. Replay crates presence
for v in ["0.10.0", "0.11.0", "0.12.0"]:
    for rel in ["Cargo.toml", "Cargo.lock", "src/main.rs"]:
        checked += 1
        if not (NOTE / "replay" / "crates" / f"v{v}" / rel).exists():
            failures.append(f"REPLAY missing: replay/crates/v{v}/{rel}")

# 4. research-index.json
try:
    idx = json.loads((ROOT / "research-index.json").read_text(encoding="utf-8"))
    for note in idx.get("notes", []):
        checked += 1
        if not (ROOT / note["path"]).exists():
            failures.append(f"INDEX path missing for {note.get('id')}: {note['path']}")
except Exception as e:  # noqa: BLE001
    failures.append(f"INDEX unparsable: {e}")

total_files = sum(1 for f in ROOT.rglob("*") if f.is_file())
print(f"check_archive: {checked} checks, {len(failures)} failures, {total_files} files in tree")
for f in failures:
    print("FAIL", f)
print("RESULT:", "PASS" if not failures else "FAIL")
sys.exit(0 if not failures else 1)

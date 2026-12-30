# Bharat Trust Log (`GW-4`)

**Incursion 2027 · Glass Wall (GovTech & Transparent Governance)**

**Live Demo:** https://bharat-trust-log-phi.vercel.app/

Bharat Trust Log makes secret changes to government records impossible to hide: every record gets a cryptographic fingerprint in a public, add-only Merkle log, and an independent watchdog catches any mismatch.

---

## Architecture (Three Untrusting Parts)

1. **Public Log (`log_server/`)**: Stores only salted/canonical SHA-256 fingerprints and metadata—never personal data. Issues Merkle inclusion proofs, consistency proofs, and Ed25519-signed checkpoints.
2. **Watchdog & Attack Arena (`monitor/`)**: Independently recomputes fingerprints from the department SQLite database, compares them against the public log and its own saved checkpoints, and runs the 6-attack **Attack Arena**.
3. **Standalone Checker (`verifier/`)**: Verifies receipts online or **completely offline** (CLI + QR code) without trusting our server, plus an HTML/JS Citizen Checker UI with an interactive Red-Tree SVG, English/Hindi/Marathi toggle, Honest Limits panel, and 1-click demo reset.

> **Honest Claim:** Bharat Trust Log is **tamper-evident** and **provable**—never "tamper-proof" or "secure". It proves nothing changed *after* logging; it cannot prove a record was true before it was logged.

---

## Verified Results (Observed Locally)

- **Test Suite (`pytest`):** **48/48 passed** across `core`, `log_server`, `monitor`, `verifier`, `bench`, and `ui`.
- **Attack Arena (`1,000` randomized attacks + `100` clean trials):**
  - **1,000 / 1,000 attacks caught** (`0` missed, `100.0%` detection rate in `27.894s`)
  - **0 false alarms** across `100` clean trials
  - Covers: `edit` (168/168), `delete` (165/165), `backdate` (164/164), `rebuild_tree` (167/167), `split_view` (175/175), `forge_signature` (161/161)
- **1,00,000-Record Benchmark (`bench/benchmark.py`):**
  - Merkle tree build: `0.1816s`
  - Proof size: `17` hashes
  - Verification (proof + Ed25519 signature): `0.288ms` avg (`0.318ms` max — well under 2 seconds)

---

## Quick Start

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt

# 1. Run full test suite (48 tests)
pytest -v

# 2. Start FastAPI Public Log + Citizen Checker UI
uvicorn log_server.app:app --reload
# Open http://127.0.0.1:8000/

# 3. Run the 1,000-trial Attack Arena
python -m monitor.arena --trials 1000 --clean-trials 100

# 4. Run the 1,00,000-record benchmark
python -m bench.benchmark --records 100000

# 5. Verify a receipt offline
python -m verifier.cli_verify --receipt path/to/receipt.json
```

---

## 7-Step Demo Story

1. **Issue records** across 3 departments (`land_records`, `rti_replies`, `certificates`) — public log shows only hashes.
2. **Verify a record** online in the Citizen Checker UI (`INTACT`) and offline via CLI/QR.
3. **Insider Edit:** Tamper a land record — Watchdog and Red-Tree SVG turn red with both expected and actual hashes.
4. **Delete & Backdate:** Delete an RTI reply and backdate a certificate — both caught immediately.
5. **Rebuild-Tree Attack:** Rewrite history and rebuild the tree — saved signed checkpoints expose it via consistency proof failure.
6. **Legal Correction:** Issue a linked `v1 -> v2` update — passes cleanly with 0 false alarms.
7. **Attack Arena, 100k Benchmark & Honest Limits:** Show `1,000/1,000` caught (`0` false alarms), `0.288ms` verification at `1,00,000` records, and the Honest Limits panel.

---

## Disclosed Libraries & Tech Stack

- **Language:** Python 3.10+ (verified on Python 3.14.7)
- **Server:** FastAPI + Uvicorn
- **Storage:** SQLite (`sqlite3`)
- **Hashing:** Python `hashlib` (SHA-256 with RFC 6962 `0x00` / `0x01` domain separation)
- **Signing:** `PyNaCl` (Ed25519)
- **QR Codes:** `qrcode` + `Pillow`
- **Tests:** `pytest` + `httpx`
- **Frontend:** Plain HTML, CSS, JavaScript, and inline SVG (English / हिन्दी / मराठी)

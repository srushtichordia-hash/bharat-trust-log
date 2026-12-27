# Bharat Trust Log (`GW-4`)

**Incursion 2027 · Glass Wall (GovTech & Transparent Governance)**

Bharat Trust Log makes secret changes to government records impossible to hide: every record gets a cryptographic fingerprint in a public, add-only Merkle log, and an independent watchdog catches any mismatch.

---

## Architecture (Three Untrusting Parts)

1. **Public Log (`log_server/`)**: Stores only salted/canonical SHA-256 fingerprints and metadata—never personal data. Issues Merkle inclusion proofs and Ed25519-signed checkpoints.
2. **Watchdog & Attack Arena (`monitor/`)**: Independently recomputes fingerprints from the department SQLite database, compares them against the public log and its own saved checkpoints, and runs the 6-attack **Attack Arena** (1,000 simulated attacks).
3. **Standalone Checker (`verifier/`)**: Verifies receipts online or **completely offline** (CLI + QR code) without trusting our server, plus an HTML/JS UI with a red-tree SVG visual, Hindi/Marathi labels, Honest Limits panel, and 1-click demo reset.

> **Honest Claim:** Bharat Trust Log is **tamper-evident** and **provable**—never "tamper-proof" or "secure". It proves nothing changed *after* logging; it cannot prove a record was true before it was logged.

---

## Directory Structure

```text
bharat-trust-log/
├── CONTRACT.md              # Shared data formats, hashing rules, API routes (Read first!)
├── README.md                # Setup, workflow, disclosed libraries
├── requirements.txt         # Python dependencies
├── config/
│   └── departments.json     # Department definitions (add a 4th via 1 JSON block)
├── core/                    # Shared crypto library (SHA-256 Merkle tree, proofs, Ed25519)
├── log_server/              # FastAPI add-only log + SQLite department DB + seed data
├── monitor/                 # Watchdog + 6 attack scripts + 1,000-attack Attack Arena
├── verifier/                # Offline CLI checker, QR generator, HTML/JS UI
│   └── ui/
├── tests/                   # pytest suite (odd tree sizes + tamper detection)
└── bench/                   # 1,00,000-record benchmark (< 2s verification)
```

---

## Quick Start

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
pytest
```

---

## Team Workflow (Issue-Driven)

1. Read [`CONTRACT.md`](./CONTRACT.md) before writing code.
2. Pick an unassigned **GitHub Issue** and assign yourself.
3. Create a branch: `git checkout -b feat/issue-<number>-<short-name>`
4. Implement, run `pytest`, and open a Pull Request into `main` with `Closes #<number>`.

---

## Disclosed Libraries & Tech Stack

- **Language:** Python 3.10+
- **Server:** FastAPI + Uvicorn
- **Storage:** SQLite (`sqlite3`)
- **Hashing:** Python `hashlib` (SHA-256 with RFC 6962 `0x00` / `0x01` domain separation)
- **Signing:** `PyNaCl` (Ed25519)
- **QR Codes:** `qrcode` + `Pillow`
- **Tests:** `pytest` + `httpx`
- **Frontend:** Plain HTML, CSS, JavaScript, and inline SVG

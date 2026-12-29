# Bharat Trust Log — Round 2 Video Demo Script (3–4 Minutes)

> **Before Recording:** Start the server (`uvicorn log_server.app:app --reload`), open `http://127.0.0.1:8000/`, and click **Demo Reset** so all 30 records are clean and Watchdog is green.

---

### 0:00 – 0:35 · The Problem & 3-Part Architecture
- **Show:** Topbar, Watchdog Green Banner (`ALL 30 RECORDS INTACT`), and the **Zero-PII Glass Wall** cards.
- **Say:**
  > "Government records like land titles and RTI replies sit on a department's own computer. If a bribed clerk edits Plot 42 from Ramesh Patil to Suresh Patil, nobody can prove it. Bharat Trust Log fixes this with three parts that don't trust each other: a Public Add-Only Log, an independent Watchdog, and an Offline Citizen Checker. Notice on the right: the Public Log stores **only salted SHA-256 hashes—zero personal data**."

### 0:35 – 1:15 · Live Issuance & Offline QR Receipt
- **Action:** Click **`+ Issue Record`**, enter a judge/custom name (e.g., `Ananya Kulkarni`, `Plot 99, Pune`), and click **Issue & Anchor**. Then switch to **Offline QR & Receipt**, click **Generate QR Receipt**, and click **Verify Offline** (`INTACT`).
- **Say:**
  > "When a new record is issued, it's hashed into our RFC 6962 Merkle tree and anchored to an Ed25519-signed root. A citizen gets a printable QR receipt they can verify completely offline—even if our server is down or compromised."

### 1:15 – 2:00 · Catching an Insider Tamper Live
- **Action:** Switch back to **Citizen Checker**, click **Simulate Tamper**, and point to the pulsing red **Watchdog Alarm Banner** and the **Red-Tree SVG**.
- **Say:**
  > "Now watch what happens if an insider secretly edits the SQLite database. The Watchdog catches it immediately, flashes red with both expected and actual hashes, and the Merkle tree turns red all the way up to the root."

### 2:00 – 2:30 · Lawful Corrections Still Work (`v1 -> v2`)
- **Action:** Click **Demo Reset**, then click **Issue Legal Correction (v2)**.
- **Say:**
  > "Legal property sales still work cleanly: instead of erasing history, a lawful update appends version 2 linked to version 1's hash—so the Watchdog stays green with zero false alarms."

### 2:30 – 3:25 · Attack Arena (1,000/1,000) & 1,00,000-Record Scale
- **Action:** Open **Attack Arena**, click **Run 1,000-Attack Stress Test** (or trigger `Rebuild Entire Tree` & `Split-View`). Then open **100k Benchmark** and click **Run 1,00,000-Record Benchmark**.
- **Say:**
  > "In our Attack Arena, we run 1,000 randomized attacks across six vectors—including rebuilding the entire Merkle tree and split-view equivocation. All 1,000 are caught with zero false alarms. And at 1,00,000 records, a proof is just 17 hashes and verifies in under 1 millisecond."

### 3:25 – 3:45 · Honest Limits & Wrap-Up
- **Action:** Scroll to **Honest Limits & Threat Model** (optionally toggle **हिन्दी / मराठी**).
- **Say:**
  > "We state our limits honestly: Bharat Trust Log is tamper-evident, not tamper-proof. It proves nothing changed after logging—never that a record was true before it was logged. Thank you!"

---

### Quick Judge Q&A Cheat Sheet
1. **"What if the government edits the DB AND rewrites the whole Public Log?"**
   → The Watchdog and citizens save earlier Ed25519-signed checkpoints. Consistency proof verification against a saved checkpoint mathematically exposes any rewrite (`REBUILD_TREE_DETECTED`).
2. **"Why not use blockchain?"**
   → A plain append-only Merkle log gives sub-millisecond verification, zero gas fees, and full privacy (zero PII on the log) without consensus overhead.
3. **"Can an offline QR check detect if the server is currently hiding new records?"**
   → No—we state this honestly in our Limits panel: an offline QR proves inclusion in a trusted checkpoint; live consistency requires comparing checkpoints with a witness/watchdog.

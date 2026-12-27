# Bharat Trust Log — Shared Contract (`Phase 0`)

> **Everyone reads this before writing code.** Any change to schemas, hashing, or API routes must be agreed on and updated here first.

---

## 1. Hashing Rules (RFC 6962 Style)

All hashes are **SHA-256** (`hashlib.sha256`), returned as lowercase 64-char hex strings in JSON, computed over raw bytes:

- **Leaf hash:** `SHA256(b"\x00" + canonical_leaf_bytes)`
- **Internal node hash:** `SHA256(b"\x01" + left_hash_bytes + right_hash_bytes)`
- **Empty tree root:** `SHA256(b"")` (64-char hex)
- **Odd node promotion:** If a level has an odd number of nodes, the last node is promoted unchanged to the next level (standard RFC 6962 / Certificate Transparency Merkle tree).

### Canonical Leaf Serialization
Before hashing, serialize the leaf payload as UTF-8 JSON with **sorted keys and no extra whitespace**:
```python
json.dumps(leaf_payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
```

---

## 2. Record & Leaf Schema

### Department Record (stored in `log_server` SQLite DB)
```json
{
  "record_id": "LAND-PUNE-0042",
  "department": "land_records",
  "version": 1,
  "status": "active",
  "prev_record_hash": null,
  "issued_at": "2027-01-15T10:30:00Z",
  "salt": "a1b2c3d4e5f6...",
  "payload": {
    "plot": "Plot 42, Pune",
    "owner": "Ramesh Patil",
    "area_sqm": 240
  }
}
```
- `status`: `"active"` | `"superseded"` | `"revoked"`
- Legal corrections create a **new record** with `version = prev + 1` and `prev_record_hash` pointing to the previous version's `leaf_hash`.

### Public Log Leaf (stored in Public Log — NO personal data)
```json
{
  "seq": 0,
  "record_id": "LAND-PUNE-0042",
  "department": "land_records",
  "version": 1,
  "status": "active",
  "prev_record_hash": null,
  "issued_at": "2027-01-15T10:30:00Z",
  "record_hash": "<sha256(canonical(salt + payload))>",
  "leaf_hash": "<sha256(0x00 + canonical(leaf_without_leaf_hash))>"
}
```
Notice: `payload` (owner names, plot details, RTI text) **never** enters the public log—only `record_hash`.

---

## 3. Signed Checkpoint Schema (Ed25519 via PyNaCl)

Checkpoints are signed over the canonical JSON of `{tree_size, root_hash, timestamp, log_id}`:
```json
{
  "log_id": "bharat-trust-log-v1",
  "tree_size": 30,
  "root_hash": "<64-char hex>",
  "timestamp": "2027-01-15T10:35:00Z",
  "signature": "<base64 Ed25519 signature>",
  "public_key": "<base64 Ed25519 verify key>"
}
```

---

## 4. Receipt Schema (For Online & Offline Verification)

```json
{
  "leaf": { "...": "..." },
  "leaf_index": 0,
  "tree_size": 30,
  "inclusion_proof": [
    {"side": "right", "hash": "<64-char hex>"}
  ],
  "checkpoint": { "...": "..." }
}
```

---

## 5. FastAPI Endpoints (`log_server/app.py`)

| Method | Path | Purpose |
| :--- | :--- | :--- |
| `GET` | `/health` | Service health + current `tree_size` |
| `POST` | `/dept/records` | Issue a new record (writes to Dept DB + appends hash to Public Log) |
| `POST` | `/dept/records/{record_id}/correct` | Issue `v2` / `revoked` linked correction |
| `GET` | `/dept/records/{record_id}` | Fetch current Dept DB record (for Monitor & Demo) |
| `GET` | `/log/entries` | List public log entries (hashes + metadata only) |
| `GET` | `/log/checkpoint` | Latest Ed25519-signed checkpoint |
| `GET` | `/log/proof/{seq}` | Inclusion proof + receipt for entry `seq` |
| `GET` | `/log/consistency?from_size=N&to_size=M` | Consistency proof between two tree sizes |
| `POST` | `/demo/reset` | One-click reset to clean 30-record seed state |

---

## 6. Seed Data (`Phase 0`)

- **3 Departments** in `config/departments.json`:
  1. `land_records` (10 synthetic records)
  2. `rti_replies` (10 synthetic records)
  3. `certificates` (10 synthetic records)
- Total: **30 synthetic records** at startup.

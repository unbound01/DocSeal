# Ledger Schema Documentation

## Overview

The evidence service uses an append-only hash chain ledger to provide tamper-evident storage of document evidence manifests.

---

## Database Schema

### Table: `ledger`

Append-only hash chain storing manifest references.

```sql
CREATE TABLE ledger (
    entry_id INTEGER PRIMARY KEY AUTOINCREMENT,
    manifest_id TEXT NOT NULL UNIQUE,
    manifest_hash TEXT NOT NULL,
    previous_hash TEXT NOT NULL,
    current_hash TEXT NOT NULL,
    timestamp TEXT NOT NULL,
    created_at TEXT NOT NULL
);
```

#### Columns

| Column | Type | Description |
|--------|------|-------------|
| `entry_id` | INTEGER | Auto-incrementing sequence number (1, 2, 3, ...) |
| `manifest_id` | TEXT | Unique identifier for the manifest (32-char hex) |
| `manifest_hash` | TEXT | SHA3-256 hash of manifest content (64-char hex) |
| `previous_hash` | TEXT | Hash from previous ledger entry (chain linkage) |
| `current_hash` | TEXT | SHA3-256 hash of this entry (computed from previous_hash + manifest_hash + timestamp) |
| `timestamp` | TEXT | ISO-8601 UTC timestamp when entry was created |
| `created_at` | TEXT | ISO-8601 UTC timestamp (same as timestamp, for audit) |

#### Constraints

- `entry_id`: Primary key, auto-increment
- `manifest_id`: Unique (prevents duplicate entries)
- **NO UPDATE operations allowed** (append-only)
- **NO DELETE operations allowed** (immutable)

---

### Table: `manifests`

Metadata for stored evidence manifests.

```sql
CREATE TABLE manifests (
    manifest_id TEXT PRIMARY KEY,
    document_name TEXT NOT NULL,
    document_hash TEXT NOT NULL,
    signature TEXT NOT NULL,
    public_key_id TEXT NOT NULL,
    local_timestamp TEXT NOT NULL,
    external_timestamp TEXT,
    timestamp_proof TEXT,
    manifest_path TEXT NOT NULL,
    created_at TEXT NOT NULL
);
```

#### Columns

| Column | Type | Description |
|--------|------|-------------|
| `manifest_id` | TEXT | Unique identifier (matches ledger.manifest_id) |
| `document_name` | TEXT | Original document filename |
| `document_hash` | TEXT | Base64-encoded SHA3-256 hash of document |
| `signature` | TEXT | Base64-encoded ML-DSA signature |
| `public_key_id` | TEXT | Hex-encoded identifier of signing key |
| `local_timestamp` | TEXT | Local system time when sealed |
| `external_timestamp` | TEXT | External timestamp authority time |
| `timestamp_proof` | TEXT | JSON proof from timestamp authority |
| `manifest_path` | TEXT | Filesystem path to manifest JSON file |
| `created_at` | TEXT | ISO-8601 UTC timestamp |

---

## Hash Chain Algorithm

### Formula

```
H_n = SHA3-256(H_{n-1} || manifest_hash || timestamp)
```

Where:
- `H_n` = current entry hash
- `H_{n-1}` = previous entry hash
- `manifest_hash` = SHA3-256 of manifest content
- `timestamp` = ISO-8601 timestamp string
- `||` = string concatenation

### Genesis Block

The first entry (entry_id = 0) is a genesis block:

```
manifest_id: "GENESIS"
manifest_hash: "0000000000000000000000000000000000000000000000000000000000000000"
previous_hash: "0000000000000000000000000000000000000000000000000000000000000000"
current_hash: SHA3-256("GENESIS_BLOCK")
```

### Chain Verification

To verify the entire chain:

1. Start with genesis block
2. For each subsequent entry:
   - Verify `previous_hash` matches previous entry's `current_hash`
   - Recompute `current_hash` using formula
   - Verify computed hash matches stored `current_hash`
3. If all entries pass, chain is valid

---

## Example Ledger Entries

### Entry 0: Genesis Block

```json
{
  "entry_id": 0,
  "manifest_id": "GENESIS",
  "manifest_hash": "0000000000000000000000000000000000000000000000000000000000000000",
  "previous_hash": "0000000000000000000000000000000000000000000000000000000000000000",
  "current_hash": "7d865e959b2466918c9863afca942d0fb89d7c9ac0c99bafc3749504ded97730",
  "timestamp": "2026-02-09T10:00:00.000000+00:00",
  "created_at": "2026-02-09T10:00:00.000000+00:00"
}
```

### Entry 1: First Document

```json
{
  "entry_id": 1,
  "manifest_id": "a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6",
  "manifest_hash": "9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08",
  "previous_hash": "7d865e959b2466918c9863afca942d0fb89d7c9ac0c99bafc3749504ded97730",
  "current_hash": "3e23e8160039594a33894f6564e1b1348bbd7a0088d42c4acb73eeaed59c009d",
  "timestamp": "2026-02-09T10:05:00.000000+00:00",
  "created_at": "2026-02-09T10:05:00.000000+00:00"
}
```

### Entry 2: Second Document

```json
{
  "entry_id": 2,
  "manifest_id": "x7y8z9a0b1c2d3e4f5g6h7i8j9k0l1m2",
  "manifest_hash": "6b86b273ff34fce19d6b804eff5a3f5747ada4eaa22f1d49c01e52ddb7875b4b",
  "previous_hash": "3e23e8160039594a33894f6564e1b1348bbd7a0088d42c4acb73eeaed59c009d",
  "current_hash": "d4735e3a265e16eee03f59718b9b5d03019c07d8b6c51f90da3a666eec13ab35",
  "timestamp": "2026-02-09T10:10:00.000000+00:00",
  "created_at": "2026-02-09T10:10:00.000000+00:00"
}
```

---

## Tamper Detection

### How Tampering is Detected

1. **Modified Entry Hash**
   - If `current_hash` is changed, verification fails
   - Recomputed hash won't match stored hash

2. **Modified Manifest Hash**
   - If `manifest_hash` is changed, recomputed `current_hash` won't match
   - Chain breaks at that entry

3. **Broken Chain Link**
   - If `previous_hash` doesn't match previous entry's `current_hash`
   - Chain verification fails immediately

4. **Deleted Entry**
   - Gap in `entry_id` sequence
   - Chain verification fails (missing link)

5. **Inserted Entry**
   - Would require recomputing all subsequent hashes
   - Impossible without access to all future timestamps

### Example: Detecting Tampering

Original chain:
```
Entry 1: previous=H0, current=H1
Entry 2: previous=H1, current=H2
Entry 3: previous=H2, current=H3
```

Tampered chain (modified Entry 2):
```
Entry 1: previous=H0, current=H1
Entry 2: previous=H1, current=H2' (modified)
Entry 3: previous=H2, current=H3  (now invalid!)
```

Verification fails because:
- Entry 3's `previous_hash` (H2) doesn't match Entry 2's `current_hash` (H2')

---

## Query Examples

### Get Latest Entry

```sql
SELECT * FROM ledger ORDER BY entry_id DESC LIMIT 1;
```

### Get Entry by Manifest ID

```sql
SELECT * FROM ledger WHERE manifest_id = 'a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6';
```

### Verify Chain Linkage

```sql
SELECT 
    l1.entry_id,
    l1.current_hash,
    l2.previous_hash,
    CASE 
        WHEN l1.current_hash = l2.previous_hash THEN 'VALID'
        ELSE 'BROKEN'
    END as chain_status
FROM ledger l1
JOIN ledger l2 ON l2.entry_id = l1.entry_id + 1
ORDER BY l1.entry_id;
```

### Count Total Entries

```sql
SELECT COUNT(*) as total_entries FROM ledger;
```

### Get Entries in Time Range

```sql
SELECT * FROM ledger 
WHERE timestamp BETWEEN '2026-02-09T00:00:00+00:00' AND '2026-02-10T00:00:00+00:00'
ORDER BY entry_id;
```

---

## Security Properties

### Immutability

- **Append-only**: New entries can only be added, never modified or deleted
- **Hash chain**: Each entry cryptographically links to previous entry
- **Tamper-evident**: Any modification breaks the chain

### Auditability

- **Complete history**: Every seal operation recorded
- **Temporal ordering**: Entries ordered by `entry_id` and `timestamp`
- **Verifiable**: Chain integrity can be verified at any time

### Non-repudiation

- **Manifest hash**: Proves exact manifest content
- **Timestamp**: Proves when entry was created
- **Chain linkage**: Proves entry order and completeness

---

## Maintenance

### Backup

```bash
# Backup database
sqlite3 evidence.db ".backup evidence_backup.db"

# Export ledger to CSV
sqlite3 evidence.db "SELECT * FROM ledger" > ledger_export.csv
```

### Integrity Check

```bash
# SQLite integrity check
sqlite3 evidence.db "PRAGMA integrity_check;"

# Verify hash chain
curl http://localhost:5000/ledger/verify
```

### Statistics

```sql
-- Total entries
SELECT COUNT(*) FROM ledger;

-- Entries per day
SELECT DATE(timestamp) as date, COUNT(*) as count
FROM ledger
GROUP BY DATE(timestamp)
ORDER BY date DESC;

-- Average entries per hour
SELECT AVG(hourly_count) as avg_per_hour
FROM (
    SELECT strftime('%Y-%m-%d %H', timestamp) as hour, COUNT(*) as hourly_count
    FROM ledger
    GROUP BY hour
);
```

---

## Migration & Upgrades

### Schema Version

Current schema version: **1.0**

### Future Enhancements

Potential additions (not implemented):
- Multi-signature support
- Cross-chain references
- Merkle tree proofs
- Batch entry support

### Backward Compatibility

- Schema changes must maintain chain integrity
- Old entries must remain verifiable
- Migration scripts must preserve all data

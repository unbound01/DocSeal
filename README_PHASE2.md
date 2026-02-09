# Evidence Service - Phase-2

Production-grade evidence service with append-only hash ledger and timestamp anchoring.

## What's New in Phase-2

Phase-2 wraps the Phase-1 cryptographic core with:
- **REST API** for remote sealing and verification
- **Append-only hash ledger** for tamper-evident audit trail
- **Persistent manifest storage** with immutable records
- **External timestamp anchoring** via RFC-3161 TSA

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements-phase2.txt
```

### 2. Start Service

```bash
python evidence_service.py
```

Service starts on `http://localhost:5000`

### 3. Seal a Document

```bash
curl -X POST http://localhost:5000/seal \
  -F "file=@document.pdf" \
  -F "name=contract.pdf"
```

Returns:
```json
{
  "status": "sealed",
  "manifest_id": "a1b2c3d4...",
  "manifest_hash": "9f86d081...",
  "ledger_entry": {...},
  "timestamp_anchor": {...}
}
```

### 4. Verify a Document

```bash
curl -X POST http://localhost:5000/verify \
  -F "file=@document.pdf" \
  -F "manifest_id=a1b2c3d4..."
```

Returns:
```json
{
  "status": "PASS",
  "document_integrity": "PASS",
  "signature_valid": "PASS",
  "ledger_inclusion": "PASS",
  "ledger_chain_valid": "PASS",
  "timestamp_reference": {...}
}
```

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Evidence Service API                     │
│                         (Flask)                              │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │   Phase-1    │  │   Ledger     │  │  Timestamp   │     │
│  │ Crypto Core  │  │  Hash Chain  │  │   Anchor     │     │
│  │              │  │              │  │              │     │
│  │ • SHA3-256   │  │ • Append-only│  │ • RFC-3161   │     │
│  │ • ML-DSA     │  │ • Tamper-    │  │ • External   │     │
│  │ • Detached   │  │   evident    │  │   TSA        │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│                                                              │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────────────┐  ┌──────────────────────┐        │
│  │   SQLite Database    │  │  Manifest Storage    │        │
│  │                      │  │                      │        │
│  │ • Ledger entries     │  │ • JSON manifests     │        │
│  │ • Manifest metadata  │  │ • Immutable files    │        │
│  └──────────────────────┘  └──────────────────────┘        │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

## Key Features

### Append-Only Hash Ledger

Every sealed document creates a ledger entry:

```
H_n = SHA3-256(H_{n-1} || manifest_hash || timestamp)
```

- **Immutable**: No updates or deletes
- **Tamper-evident**: Any modification breaks the chain
- **Auditable**: Complete history of all operations

### Timestamp Anchoring

Each manifest includes external timestamp:

- **Primary**: RFC-3161 timestamp authority (freetsa.org)
- **Fallback**: Public hash anchor
- **Proof**: Stored in manifest for verification

### Verification

Four-layer verification:
1. **Document integrity**: SHA3-256 hash match
2. **Signature validity**: ML-DSA signature verification
3. **Ledger inclusion**: Manifest exists in ledger
4. **Chain integrity**: Entire ledger chain is valid

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/seal` | Seal document and add to ledger |
| POST | `/verify` | Verify document against manifest |
| GET | `/manifest/{id}` | Retrieve manifest by ID |
| GET | `/ledger/latest` | Get latest ledger entry |
| GET | `/ledger/verify` | Verify entire ledger chain |
| GET | `/health` | Health check |

See [API_EXAMPLES.md](API_EXAMPLES.md) for detailed examples.

## Testing

Run the comprehensive test suite:

```bash
python test_phase2.py
```

Tests:
- ✓ Seal two documents
- ✓ Verify ledger chaining
- ✓ Verify documents
- ✓ Detect ledger tampering
- ✓ Verify after restart

## Deployment

### Local

```bash
python evidence_service.py
```

### Docker

```bash
docker-compose up -d
```

See [DEPLOYMENT.md](DEPLOYMENT.md) for production deployment.

## Documentation

- [API Examples](API_EXAMPLES.md) - Complete API reference
- [Ledger Schema](LEDGER_SCHEMA.md) - Database schema and hash chain
- [Deployment Guide](DEPLOYMENT.md) - Local and production deployment
- [Phase-2 Validation](PHASE2_VALIDATION.md) - Requirements verification

## Files

### Phase-2 Files
- `evidence_service.py` - Main service implementation
- `test_phase2.py` - Test suite
- `requirements-phase2.txt` - Dependencies
- `Dockerfile` - Container image
- `docker-compose.yml` - Container orchestration

### Phase-1 Files (Immutable)
- `crypto_seal.py` - Cryptographic core
- `requirements.txt` - Phase-1 dependencies

### Generated at Runtime
- `evidence.db` - SQLite database (ledger + metadata)
- `manifests/` - Directory of manifest JSON files
- `keypair.bin` - ML-DSA keypair (from Phase-1)

## Security

### What Phase-2 Provides
- Tamper-evident audit trail
- Persistent evidence storage
- External timestamp anchoring
- Ledger chain verification

### What Phase-1 Provides (Unchanged)
- Document integrity (SHA3-256)
- Authenticity (ML-DSA signatures)
- Post-quantum security

### Production Considerations
- Add authentication (JWT, API keys)
- Use HTTPS/TLS
- Use PostgreSQL instead of SQLite
- Use S3 for manifest storage
- Add rate limiting
- Enable monitoring

## Limitations

**Intentionally NOT Included** (MVP scope):
- User authentication
- Authorization/access control
- Web UI
- Multi-tenancy
- Key rotation
- Certificate chains

These are for Phase-3+.

## License

Same as Phase-1.

## Support

For issues or questions, see documentation files or create an issue.

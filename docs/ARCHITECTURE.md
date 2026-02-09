# Architecture & Design Decisions

## Core Principles

1. **Detached Signatures**: Documents remain unmodified; signatures stored separately
2. **Deterministic Output**: Same input + key produces identical manifest (except timestamp)
3. **Post-Quantum Security**: ML-DSA resists quantum computer attacks
4. **Fail-Safe Design**: All errors result in clear messages and non-zero exit codes

## Cryptographic Stack

### Hash Algorithm: SHA3-256
- FIPS 202 standard
- 256-bit output (32 bytes)
- Collision-resistant
- Quantum-resistant (hash functions are not broken by quantum computers)

### Signature Algorithm: ML-DSA-65 (Dilithium3)
- NIST Post-Quantum Cryptography standard
- Based on lattice cryptography (Module-LWE)
- Security level: NIST Level 3 (equivalent to AES-192)
- Public key: 1952 bytes
- Secret key: 4000 bytes
- Signature: ~3293 bytes

## Data Flow

### Sealing Process
```
Document → SHA3-256 → Hash (32 bytes)
                        ↓
                   ML-DSA Sign
                        ↓
                   Signature → Base64 → Manifest (JSON)
```

### Verification Process
```
Document → SHA3-256 → Hash (32 bytes)
                        ↓
                   Compare with manifest hash
                        ↓
Manifest → Base64 Decode → Signature
                        ↓
                   ML-DSA Verify
                        ↓
                   PASS or FAIL
```

## Manifest Structure

```json
{
  "algorithm": {
    "hash": "SHA3-256",           // Hash algorithm identifier
    "signature": "ML-DSA-65"      // Signature algorithm identifier
  },
  "document": {
    "hash": "base64..."           // SHA3-256 hash of document
  },
  "signature": {
    "value": "base64...",         // ML-DSA signature of hash
    "public_key_id": "hex..."     // SHA3-256 of public key
  },
  "timestamp": "ISO-8601"         // UTC timestamp
}
```

### Design Rationale

- **Sorted keys**: Ensures deterministic JSON output
- **Base64 encoding**: Human-readable binary data
- **Public key ID**: Allows key rotation and identification
- **Timestamp**: Provides temporal context (not cryptographically verified)
- **Algorithm fields**: Enables future algorithm upgrades

## Key Management

- Single keypair per working directory
- Stored in `keypair.bin` (binary format)
- Format: `public_key (1952 bytes) + secret_key (4000 bytes)`
- Generated on first use
- Reused for all subsequent operations

### Key Identifier
- Computed as: `SHA3-256(public_key)`
- Provides stable, collision-resistant identifier
- Allows verification of key match without exposing full key

## Security Properties

### What This Tool Provides
- **Integrity**: Detects any modification to the document
- **Authenticity**: Proves document was signed by holder of secret key
- **Non-repudiation**: Signer cannot deny signing (given secure key storage)
- **Post-quantum security**: Resistant to quantum computer attacks

### What This Tool Does NOT Provide
- **Confidentiality**: Documents are not encrypted
- **Timestamping authority**: Timestamps are self-asserted
- **Key distribution**: No PKI or certificate infrastructure
- **Revocation**: No mechanism to revoke signatures

## Error Handling

All errors result in:
1. Clear error message to stderr
2. Exit code 1
3. No partial output files

### Error Categories
- File I/O errors (missing files, permissions)
- Cryptographic errors (invalid signatures, key mismatches)
- Format errors (malformed JSON, invalid base64)
- Algorithm errors (unsupported algorithms)

## Performance Characteristics

### Time Complexity
- Hashing: O(n) where n = file size
- Signing: O(1) - constant time for 32-byte hash
- Verification: O(n) for hashing + O(1) for signature verification

### Space Complexity
- Memory: O(1) - streaming hash computation
- Disk: O(1) - manifest size is constant (~4KB)

### Typical Performance
- Hashing: ~500 MB/s (depends on CPU)
- Signing: ~1ms per signature
- Verification: ~2ms per signature

## Dependencies

### Required
- Python 3.8+
- pqcrypto 0.1.5 (provides Dilithium implementation)

### Standard Library
- hashlib (SHA3-256)
- json (manifest serialization)
- base64 (binary encoding)
- pathlib (file handling)
- datetime (timestamps)

## Future Considerations

### Potential Enhancements (NOT IMPLEMENTED)
- Multiple signature algorithms
- Batch signing/verification
- Key rotation support
- Trusted timestamping
- Certificate chain validation
- Hardware security module (HSM) integration

### Algorithm Migration Path
If algorithms need upgrading:
1. Add new algorithm identifiers
2. Update `seal_document()` to use new algorithms
3. Update `verify_document()` to support both old and new
4. Deprecate old algorithms after transition period

## Testing Strategy

### Unit Tests (test_demo.py)
1. Document creation
2. Successful sealing
3. Successful verification
4. Failed verification (modified document)

### Manual Testing
- Large files (>1GB)
- Binary files (PDFs, images, executables)
- Permission errors
- Disk full scenarios
- Corrupted manifests

## Compliance & Standards

- **FIPS 202**: SHA3-256 hash function
- **NIST PQC**: ML-DSA (Dilithium) signature scheme
- **RFC 4648**: Base64 encoding
- **RFC 3339**: ISO-8601 timestamp format
- **POSIX**: Exit codes and file handling

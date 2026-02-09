# Cryptographic Evidence Sealing Tool

Production-grade command-line tool for detached evidence sealing and verification using post-quantum cryptography.

## Features

- **Post-Quantum Security**: Uses ML-DSA (Dilithium3) for digital signatures
- **Cryptographic Hash**: SHA3-256 for document integrity
- **Detached Signatures**: Does not modify original documents
- **Deterministic Output**: Stable JSON manifest format
- **Production-Ready**: Proper error handling and validation

## Requirements

- Python 3.8 or higher
- pqcrypto library

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Seal a Document

Create a detached signature manifest for any file:

```bash
python crypto_seal.py seal <input_file> <output_manifest.json>
```

Example:
```bash
python crypto_seal.py seal document.pdf evidence.json
```

This will:
1. Compute SHA3-256 hash of the document
2. Generate or load ML-DSA keypair (saved to `keypair.bin`)
3. Sign the document hash
4. Output a JSON manifest with signature and metadata

### Verify a Document

Verify a document against its manifest:

```bash
python crypto_seal.py verify <input_file> <manifest.json>
```

Example:
```bash
python crypto_seal.py verify document.pdf evidence.json
```

This will:
1. Re-compute the document hash
2. Compare with the hash in the manifest
3. Verify the ML-DSA signature
4. Output PASS or FAIL result

## Manifest Format

The output manifest is a human-readable JSON file:

```json
{
  "algorithm": {
    "hash": "SHA3-256",
    "signature": "ML-DSA-65"
  },
  "document": {
    "hash": "base64-encoded-hash"
  },
  "signature": {
    "public_key_id": "hex-encoded-key-identifier",
    "value": "base64-encoded-signature"
  },
  "timestamp": {
    "type": "local-system-time",
    "value": "2026-02-08T12:34:56.789012+00:00"
  }
}
```

## Key Management

- Keypair is automatically generated on first use
- Stored in `keypair.bin` (keep this file secure!)
- Same keypair is reused for all subsequent operations
- Public key identifier is included in manifests for verification

## Security Properties

- **Detached signatures**: Original documents remain unmodified
- **Post-quantum secure**: ML-DSA resists quantum computer attacks
- **Collision-resistant hashing**: SHA3-256 provides 256-bit security
- **Deterministic output**: Same input produces same manifest (given same key and timestamp)
- **No network dependencies**: Fully offline operation
- **No external services**: All cryptography performed locally

## Error Handling

The tool fails safely with clear error messages:
- Missing files
- Invalid manifests
- Signature verification failures
- Hash mismatches
- Key mismatches

Exit codes:
- `0`: Success
- `1`: Error or verification failure

## Cryptographic Algorithms

- **Hash**: SHA3-256 (FIPS 202)
- **Signature**: ML-DSA-65 (Dilithium3, NIST PQC standard)
- **Key Size**: 1952 bytes (public), 4000 bytes (secret)
- **Signature Size**: ~3293 bytes

## Limitations

- Does not embed signatures into PDFs
- Does not support RSA, ECDSA, or classical algorithms
- No GUI, database, or network features
- Single keypair per working directory

## Testing

See `test_demo.py` for example usage and test cases.

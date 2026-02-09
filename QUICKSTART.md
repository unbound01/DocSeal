# Quick Start Guide

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

## Basic Usage

### Seal a Document

```bash
python crypto_seal.py seal document.pdf evidence.json
```

Output:
```
Generated new keypair: keypair.bin
✓ Document sealed successfully
  Document: document.pdf
  Manifest: evidence.json
  Hash: xJ8VqKqN5zF3h8YvGxKJN2pQrS4t...
  Key ID: a1b2c3d4e5f6g7h8...
```

### Verify a Document

```bash
python crypto_seal.py verify document.pdf evidence.json
```

Output (success):
```
============================================================
VERIFICATION RESULT: PASS
============================================================
Hash match:        ✓ PASS
Signature valid:   ✓ PASS
Key ID match:      ✓ PASS

Document: document.pdf
Manifest: evidence.json
```

Output (failure):
```
============================================================
VERIFICATION RESULT: FAIL
============================================================
Hash match:        ✗ FAIL
  Expected: xJ8VqKqN5zF3h8YvGxKJN2pQrS4t...
  Current:  yK9WrLrO6aG4i9ZwHyLKO3qRsT5u...
Signature valid:   ✗ FAIL
Key ID match:      ✓ PASS

Document: document.pdf
Manifest: evidence.json
```

## Run Tests

```bash
python test_demo.py
```

This will:
1. Create a sample PDF document
2. Seal it with a cryptographic signature
3. Verify the original document (PASS)
4. Modify the document
5. Verify the modified document (FAIL)

## Files Generated

- `keypair.bin` - Your ML-DSA keypair (keep secure!)
- `evidence.json` - Detached signature manifest
- `sample_document.pdf` - Test document (from test_demo.py)

## Important Notes

- The keypair is generated once and reused
- Keep `keypair.bin` secure - it's your signing key
- Manifests are portable and human-readable
- Documents are never modified (detached signatures)
- Verification requires the same keypair used for sealing

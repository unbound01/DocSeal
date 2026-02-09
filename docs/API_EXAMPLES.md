# API Examples

## Base URL
```
http://localhost:5000
```

## Endpoints

### 1. Health Check

```bash
curl http://localhost:5000/health
```

Response:
```json
{
  "status": "healthy",
  "service": "evidence-service"
}
```

---

### 2. Seal a Document

```bash
curl -X POST http://localhost:5000/seal \
  -F "file=@document.pdf" \
  -F "name=contract.pdf"
```

Response:
```json
{
  "status": "sealed",
  "manifest_id": "a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6",
  "manifest_hash": "9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08",
  "document_hash": "xJ8VqKqN5zF3h8YvGxKJN2pQrS4tU5vW6xY7zA8bB9c=",
  "ledger_entry": {
    "entry_id": 2,
    "manifest_id": "a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6",
    "manifest_hash": "9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08",
    "previous_hash": "7d865e959b2466918c9863afca942d0fb89d7c9ac0c99bafc3749504ded97730",
    "current_hash": "3e23e8160039594a33894f6564e1b1348bbd7a0088d42c4acb73eeaed59c009d",
    "timestamp": "2026-02-09T12:00:00.000000+00:00"
  },
  "timestamp_anchor": {
    "type": "rfc3161-tsa",
    "authority": "freetsa.org",
    "timestamp": "2026-02-09T12:00:00.123456+00:00",
    "data_hash": "abc123...",
    "status": "success"
  }
}
```

---

### 3. Verify a Document

```bash
curl -X POST http://localhost:5000/verify \
  -F "file=@document.pdf" \
  -F "manifest_id=a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6"
```

Response (Success):
```json
{
  "status": "PASS",
  "document_integrity": "PASS",
  "signature_valid": "PASS",
  "ledger_inclusion": "PASS",
  "ledger_chain_valid": "PASS",
  "ledger_chain_error": null,
  "timestamp_reference": {
    "type": "rfc3161-tsa",
    "authority": "freetsa.org",
    "timestamp": "2026-02-09T12:00:00.123456+00:00",
    "data_hash": "abc123...",
    "status": "success"
  },
  "manifest_id": "a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6"
}
```

Response (Failure):
```json
{
  "status": "FAIL",
  "document_integrity": "FAIL",
  "signature_valid": "FAIL",
  "ledger_inclusion": "PASS",
  "ledger_chain_valid": "PASS",
  "ledger_chain_error": null,
  "timestamp_reference": {...},
  "manifest_id": "a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6"
}
```

---

### 4. Get Manifest

```bash
curl http://localhost:5000/manifest/a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6
```

Response:
```json
{
  "algorithm": {
    "hash": "SHA3-256",
    "signature": "ML-DSA-65"
  },
  "document": {
    "name": "contract.pdf",
    "hash": "xJ8VqKqN5zF3h8YvGxKJN2pQrS4tU5vW6xY7zA8bB9c="
  },
  "signature": {
    "public_key_id": "a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0u1v2w3x4y5z6a7b8c9d0e1f2",
    "value": "VGhpcyBpcyBhbiBleGFtcGxlIGJhc2U2NC1lbmNvZGVkIE1MLURTQSBzaWduYXR1cmU..."
  },
  "timestamp": {
    "type": "local-system-time",
    "value": "2026-02-09T12:00:00.000000+00:00",
    "external_anchor": {
      "type": "rfc3161-tsa",
      "authority": "freetsa.org",
      "timestamp": "2026-02-09T12:00:00.123456+00:00",
      "data_hash": "abc123...",
      "status": "success"
    }
  }
}
```

---

### 5. Get Latest Ledger Entry

```bash
curl http://localhost:5000/ledger/latest
```

Response:
```json
{
  "entry_id": 5,
  "manifest_id": "a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6",
  "manifest_hash": "9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08",
  "previous_hash": "7d865e959b2466918c9863afca942d0fb89d7c9ac0c99bafc3749504ded97730",
  "current_hash": "3e23e8160039594a33894f6564e1b1348bbd7a0088d42c4acb73eeaed59c009d",
  "timestamp": "2026-02-09T12:00:00.000000+00:00"
}
```

---

### 6. Verify Ledger Chain

```bash
curl http://localhost:5000/ledger/verify
```

Response (Valid):
```json
{
  "status": "VALID",
  "entry_count": 10,
  "error": null
}
```

Response (Invalid):
```json
{
  "status": "INVALID",
  "entry_count": 10,
  "error": "Chain break at entry 5: previous_hash mismatch"
}
```

---

## Python Client Example

```python
import requests

# Seal a document
with open('document.pdf', 'rb') as f:
    response = requests.post(
        'http://localhost:5000/seal',
        files={'file': ('document.pdf', f)},
        data={'name': 'contract.pdf'}
    )
    result = response.json()
    manifest_id = result['manifest_id']
    print(f"Sealed: {manifest_id}")

# Verify the document
with open('document.pdf', 'rb') as f:
    response = requests.post(
        'http://localhost:5000/verify',
        files={'file': ('document.pdf', f)},
        data={'manifest_id': manifest_id}
    )
    result = response.json()
    print(f"Verification: {result['status']}")
```

---

## cURL Script Example

```bash
#!/bin/bash

# Seal a document
RESPONSE=$(curl -s -X POST http://localhost:5000/seal \
  -F "file=@document.pdf" \
  -F "name=contract.pdf")

MANIFEST_ID=$(echo $RESPONSE | jq -r '.manifest_id')
echo "Manifest ID: $MANIFEST_ID"

# Verify the document
curl -X POST http://localhost:5000/verify \
  -F "file=@document.pdf" \
  -F "manifest_id=$MANIFEST_ID" | jq
```

---

## Error Responses

### 400 Bad Request
```json
{
  "error": "No file provided"
}
```

### 404 Not Found
```json
{
  "error": "Manifest not found"
}
```

### 500 Internal Server Error
```json
{
  "error": "Internal server error"
}
```

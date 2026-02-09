#!/usr/bin/env python3
"""
Production-grade cryptographic evidence sealing and verification tool.
Uses ML-DSA (Dilithium) for post-quantum signatures and SHA3-256 for hashing.
"""

import sys
import json
import base64
import hashlib
from pathlib import Path
from datetime import datetime, timezone
from typing import Tuple, Dict

try:
    from pqcrypto.sign.ml_dsa_65 import generate_keypair, sign, verify
except ImportError:
    print("ERROR: pqcrypto library not found.", file=sys.stderr)
    print("Install with: pip install pqcrypto", file=sys.stderr)
    sys.exit(1)


# Constants
HASH_ALGORITHM = "SHA3-256"
SIGNATURE_ALGORITHM = "ML-DSA-65"  # Dilithium3 corresponds to ML-DSA-65
KEY_FILE = "keypair.bin"


def compute_document_hash(file_path: Path) -> bytes:
    """
    Compute SHA3-256 hash of file contents.
    
    Args:
        file_path: Path to the document
        
    Returns:
        32-byte hash digest
    """
    hasher = hashlib.sha3_256()
    
    try:
        with open(file_path, 'rb') as f:
            # Read in chunks to handle large files efficiently
            while chunk := f.read(8192):
                hasher.update(chunk)
    except FileNotFoundError:
        print(f"ERROR: File not found: {file_path}", file=sys.stderr)
        sys.exit(1)
    except PermissionError:
        print(f"ERROR: Permission denied: {file_path}", file=sys.stderr)
        sys.exit(1)
    
    return hasher.digest()


def load_or_generate_keypair() -> Tuple[bytes, bytes]:
    """
    Load existing keypair or generate new one.
    
    CRITICAL: Keypair is generated ONCE and reused deterministically.
    - If keypair.bin exists: load and reuse it
    - If keypair.bin missing: generate new keypair and save
    - NEVER regenerate silently (breaks verification)
    
    Returns:
        Tuple of (public_key, secret_key)
    """
    key_path = Path(KEY_FILE)
    
    if key_path.exists():
        try:
            with open(key_path, 'rb') as f:
                data = f.read()
                # ML-DSA-65: public key is 1952 bytes, secret key is 4032 bytes
                if len(data) != 5984:
                    print("ERROR: Invalid keypair file size", file=sys.stderr)
                    print(f"Expected 5984 bytes, got {len(data)} bytes", file=sys.stderr)
                    print("Delete keypair.bin to generate new keypair", file=sys.stderr)
                    sys.exit(1)
                
                public_key = data[:1952]
                secret_key = data[1952:]
                return public_key, secret_key
        except Exception as e:
            print(f"ERROR: Failed to load keypair: {e}", file=sys.stderr)
            sys.exit(1)
    else:
        return generate_and_save_keypair()


def generate_and_save_keypair() -> Tuple[bytes, bytes]:
    """
    Generate new ML-DSA keypair and save to disk.
    
    Returns:
        Tuple of (public_key, secret_key)
    """
    public_key, secret_key = generate_keypair()
    
    try:
        with open(KEY_FILE, 'wb') as f:
            f.write(public_key + secret_key)
        print(f"Generated new keypair: {KEY_FILE}", file=sys.stderr)
    except Exception as e:
        print(f"WARNING: Failed to save keypair: {e}", file=sys.stderr)
    
    return public_key, secret_key


def compute_key_identifier(public_key: bytes) -> str:
    """
    Compute a stable identifier for the public key.
    
    Args:
        public_key: Raw public key bytes
        
    Returns:
        Hex-encoded SHA3-256 hash of the public key
    """
    return hashlib.sha3_256(public_key).hexdigest()


def seal_document(input_file: Path, output_manifest: Path) -> None:
    """
    Seal a document by computing its hash and signing it.
    
    Args:
        input_file: Path to document to seal
        output_manifest: Path to output JSON manifest
    """
    # Compute document hash
    doc_hash = compute_document_hash(input_file)
    
    # Load or generate keypair
    public_key, secret_key = load_or_generate_keypair()
    
    # Sign the document hash
    signature = sign(secret_key, doc_hash)
    
    # Create manifest with deterministic key ordering
    manifest = {
        "algorithm": {
            "hash": HASH_ALGORITHM,
            "signature": SIGNATURE_ALGORITHM
        },
        "document": {
            "hash": base64.b64encode(doc_hash).decode('ascii')
        },
        "signature": {
            "value": base64.b64encode(signature).decode('ascii'),
            "public_key_id": compute_key_identifier(public_key)
        },
        "timestamp": {
            "type": "local-system-time",
            "value": datetime.now(timezone.utc).isoformat()
        }
    }
    
    # Write manifest with stable key order
    try:
        with open(output_manifest, 'w', encoding='utf-8') as f:
            json.dump(manifest, f, indent=2, sort_keys=True, ensure_ascii=True)
            f.write('\n')  # Trailing newline for POSIX compliance
        
        print(f"✓ Document sealed successfully")
        print(f"  Document: {input_file}")
        print(f"  Manifest: {output_manifest}")
        print(f"  Hash: {manifest['document']['hash'][:32]}...")
        print(f"  Key ID: {manifest['signature']['public_key_id'][:16]}...")
    except Exception as e:
        print(f"ERROR: Failed to write manifest: {e}", file=sys.stderr)
        sys.exit(1)


def verify_document(input_file: Path, manifest_file: Path) -> None:
    """
    Verify a document against its detached manifest.
    
    Args:
        input_file: Path to document to verify
        manifest_file: Path to JSON manifest
    """
    # Load manifest
    try:
        with open(manifest_file, 'r', encoding='utf-8') as f:
            manifest = json.load(f)
    except FileNotFoundError:
        print(f"ERROR: Manifest not found: {manifest_file}", file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"ERROR: Invalid manifest JSON: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Validate manifest structure
    try:
        expected_hash_alg = manifest['algorithm']['hash']
        expected_sig_alg = manifest['algorithm']['signature']
        expected_hash = base64.b64decode(manifest['document']['hash'])
        signature = base64.b64decode(manifest['signature']['value'])
        expected_key_id = manifest['signature']['public_key_id']
    except (KeyError, base64.binascii.Error) as e:
        print(f"ERROR: Malformed manifest: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Verify algorithms match
    if expected_hash_alg != HASH_ALGORITHM:
        print(f"ERROR: Unsupported hash algorithm: {expected_hash_alg}", file=sys.stderr)
        sys.exit(1)
    
    if expected_sig_alg != SIGNATURE_ALGORITHM:
        print(f"ERROR: Unsupported signature algorithm: {expected_sig_alg}", file=sys.stderr)
        sys.exit(1)
    
    # Compute current document hash
    current_hash = compute_document_hash(input_file)
    
    # Check hash match
    hash_match = (current_hash == expected_hash)
    
    # Load public key
    public_key, _ = load_or_generate_keypair()
    current_key_id = compute_key_identifier(public_key)
    
    # Check key ID match
    key_match = (current_key_id == expected_key_id)
    
    if not key_match:
        print("=" * 60)
        print("VERIFICATION RESULT: FAIL")
        print("=" * 60)
        print(f"✗ Key mismatch")
        print(f"  Expected key ID: {expected_key_id[:16]}...")
        print(f"  Current key ID:  {current_key_id[:16]}...")
        print("\nThe document was signed with a different key.")
        sys.exit(1)
    
    # Verify signature
    signature_valid = False
    try:
        # verify() returns None on success, raises ValueError on failure
        verify(public_key, current_hash, signature)
        signature_valid = True
    except ValueError:
        signature_valid = False
    except Exception as e:
        print(f"ERROR: Signature verification failed: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Output results
    print("=" * 60)
    if hash_match and signature_valid:
        print("VERIFICATION RESULT: PASS")
    else:
        print("VERIFICATION RESULT: FAIL")
    print("=" * 60)
    
    print(f"Hash match:        {'✓ PASS' if hash_match else '✗ FAIL'}")
    if not hash_match:
        print(f"  Expected: {base64.b64encode(expected_hash).decode('ascii')[:32]}...")
        print(f"  Current:  {base64.b64encode(current_hash).decode('ascii')[:32]}...")
    
    print(f"Signature valid:   {'✓ PASS' if signature_valid else '✗ FAIL'}")
    print(f"Key ID match:      ✓ PASS")
    
    print(f"\nDocument: {input_file}")
    print(f"Manifest: {manifest_file}")
    
    if not (hash_match and signature_valid):
        sys.exit(1)


def main():
    """Main entry point for the CLI tool."""
    if len(sys.argv) < 2:
        print("Usage:", file=sys.stderr)
        print("  seal <input_file> <output_manifest.json>", file=sys.stderr)
        print("  verify <input_file> <manifest.json>", file=sys.stderr)
        sys.exit(1)
    
    command = sys.argv[1].lower()
    
    if command == "seal":
        if len(sys.argv) != 4:
            print("Usage: seal <input_file> <output_manifest.json>", file=sys.stderr)
            sys.exit(1)
        
        input_file = Path(sys.argv[2])
        output_manifest = Path(sys.argv[3])
        seal_document(input_file, output_manifest)
    
    elif command == "verify":
        if len(sys.argv) != 4:
            print("Usage: verify <input_file> <manifest.json>", file=sys.stderr)
            sys.exit(1)
        
        input_file = Path(sys.argv[2])
        manifest_file = Path(sys.argv[3])
        verify_document(input_file, manifest_file)
    
    else:
        print(f"ERROR: Unknown command: {command}", file=sys.stderr)
        print("Valid commands: seal, verify", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

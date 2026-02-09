#!/usr/bin/env python3
"""
Basic tests for Evidence Sealing Service
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crypto_seal import compute_document_hash, load_or_generate_keypair

def test_hash_computation():
    """Test document hashing"""
    test_data = b"Hello, World!"
    hash_value = compute_document_hash(test_data)
    assert len(hash_value) == 32  # SHA3-256 produces 32 bytes
    print("✓ Hash computation test passed")

def test_keypair_generation():
    """Test keypair generation"""
    public_key, secret_key = load_or_generate_keypair()
    assert len(public_key) == 1952  # ML-DSA-65 public key size
    assert len(secret_key) == 4032  # ML-DSA-65 secret key size
    print("✓ Keypair generation test passed")

if __name__ == "__main__":
    print("Running basic tests...")
    test_hash_computation()
    test_keypair_generation()
    print("\n✅ All tests passed!")

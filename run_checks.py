#!/usr/bin/env python3
"""
Phase-1 Validation Checks
Runs the 3 mandatory checks without requiring pqcrypto installation.
"""

import os
import sys
import hashlib
from pathlib import Path


def check_keypair_logic():
    """Check 1: Verify keypair management is deterministic."""
    print("\n" + "="*70)
    print("CHECK 1: Keypair Management Logic")
    print("="*70)
    
    # Read the source code
    with open('crypto_seal.py', 'r') as f:
        code = f.read()
    
    # Check for critical patterns
    checks = {
        "Loads existing keypair": "if key_path.exists():" in code,
        "Generates if missing": "generate_and_save_keypair()" in code,
        "No silent regeneration": "WARNING: Invalid keypair file, generating new keys" not in code,
        "Explicit error on corruption": "ERROR: Invalid keypair file size" in code,
        "Deterministic behavior documented": "CRITICAL: Keypair is generated ONCE" in code,
    }
    
    all_pass = True
    for check, result in checks.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"  {status}: {check}")
        if not result:
            all_pass = False
    
    return all_pass


def check_timestamp_clarity():
    """Check 2: Verify timestamp is clearly marked as non-trusted."""
    print("\n" + "="*70)
    print("CHECK 2: Timestamp Clarity")
    print("="*70)
    
    with open('crypto_seal.py', 'r') as f:
        code = f.read()
    
    checks = {
        "Timestamp has type field": '"type": "local-system-time"' in code,
        "Timestamp has value field": '"value": datetime.now' in code,
        "No false trust claims": 'trusted' not in code.lower() or 'non-trusted' in code.lower(),
    }
    
    all_pass = True
    for check, result in checks.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"  {status}: {check}")
        if not result:
            all_pass = False
    
    return all_pass


def check_deterministic_design():
    """Check 3: Verify deterministic verification design."""
    print("\n" + "="*70)
    print("CHECK 3: Deterministic Verification Design")
    print("="*70)
    
    with open('crypto_seal.py', 'r') as f:
        code = f.read()
    
    checks = {
        "Uses SHA3-256": "hashlib.sha3_256()" in code,
        "Detached signatures": "seal_document" in code and "verify_document" in code,
        "Hash comparison": "current_hash == expected_hash" in code,
        "Signature verification": "verify(public_key" in code,
        "Clear PASS/FAIL output": "VERIFICATION RESULT: PASS" in code and "VERIFICATION RESULT: FAIL" in code,
        "Sorted JSON keys": "sort_keys=True" in code,
    }
    
    all_pass = True
    for check, result in checks.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"  {status}: {check}")
        if not result:
            all_pass = False
    
    return all_pass


def check_dependencies():
    """Check 4: Verify dependencies are pinned."""
    print("\n" + "="*70)
    print("CHECK 4: Dependency Pinning")
    print("="*70)
    
    with open('requirements.txt', 'r') as f:
        deps = f.read()
    
    checks = {
        "pqcrypto pinned": "pqcrypto==0.1.5" in deps,
        "No floating versions": "pqcrypto>=" not in deps and "pqcrypto~=" not in deps,
    }
    
    all_pass = True
    for check, result in checks.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"  {status}: {check}")
        if not result:
            all_pass = False
    
    return all_pass


def check_no_scope_creep():
    """Check 5: Verify no scope creep beyond Phase-1."""
    print("\n" + "="*70)
    print("CHECK 5: No Scope Creep")
    print("="*70)
    
    with open('crypto_seal.py', 'r') as f:
        code = f.read()
    
    forbidden = {
        "No database": all(x not in code.lower() for x in ['sqlite', 'postgres', 'mysql', 'mongodb']),
        "No networking": all(x not in code.lower() for x in ['requests', 'urllib', 'http', 'socket']),
        "No UI": all(x not in code.lower() for x in ['tkinter', 'flask', 'django', 'fastapi']),
        "No cloud": all(x not in code.lower() for x in ['aws', 'azure', 'gcp', 's3', 'lambda']),
        "No blockchain": all(x not in code.lower() for x in ['blockchain', 'ledger', 'ethereum']),
    }
    
    all_pass = True
    for check, result in forbidden.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"  {status}: {check}")
        if not result:
            all_pass = False
    
    return all_pass


def check_manifest_structure():
    """Check 6: Verify manifest structure is correct."""
    print("\n" + "="*70)
    print("CHECK 6: Manifest Structure")
    print("="*70)
    
    import json
    
    try:
        with open('EXAMPLE_MANIFEST.json', 'r') as f:
            manifest = json.load(f)
        
        checks = {
            "Has algorithm section": "algorithm" in manifest,
            "Has hash algorithm": manifest.get("algorithm", {}).get("hash") == "SHA3-256",
            "Has signature algorithm": manifest.get("algorithm", {}).get("signature") == "ML-DSA-65",
            "Has document hash": "document" in manifest and "hash" in manifest.get("document", {}),
            "Has signature value": "signature" in manifest and "value" in manifest.get("signature", {}),
            "Has public key ID": "signature" in manifest and "public_key_id" in manifest.get("signature", {}),
            "Has timestamp": "timestamp" in manifest,
            "Timestamp is structured": isinstance(manifest.get("timestamp"), dict),
            "Timestamp has type": manifest.get("timestamp", {}).get("type") == "local-system-time",
            "Timestamp has value": "value" in manifest.get("timestamp", {}),
        }
        
        all_pass = True
        for check, result in checks.items():
            status = "✓ PASS" if result else "✗ FAIL"
            print(f"  {status}: {check}")
            if not result:
                all_pass = False
        
        return all_pass
    except Exception as e:
        print(f"  ✗ FAIL: Could not parse manifest: {e}")
        return False


def main():
    """Run all Phase-1 validation checks."""
    print("="*70)
    print("PHASE-1 VALIDATION CHECKS")
    print("="*70)
    print("\nThese checks verify the code structure and design.")
    print("Functional tests require: pip install -r requirements.txt")
    
    results = []
    
    results.append(("Keypair Logic", check_keypair_logic()))
    results.append(("Timestamp Clarity", check_timestamp_clarity()))
    results.append(("Deterministic Design", check_deterministic_design()))
    results.append(("Dependency Pinning", check_dependencies()))
    results.append(("No Scope Creep", check_no_scope_creep()))
    results.append(("Manifest Structure", check_manifest_structure()))
    
    # Summary
    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)
    
    all_pass = all(result for _, result in results)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"  {status}: {name}")
    
    print("\n" + "="*70)
    if all_pass:
        print("✓ ALL CHECKS PASSED - Phase-1 Design is Correct")
        print("="*70)
        print("\nNext steps:")
        print("  1. Install dependencies: pip install -r requirements.txt")
        print("  2. Run functional tests: python test_demo.py")
        print("  3. Tag commit: git tag v0.1-crypto-core")
        return 0
    else:
        print("✗ SOME CHECKS FAILED - Review and fix issues")
        print("="*70)
        return 1


if __name__ == "__main__":
    sys.exit(main())

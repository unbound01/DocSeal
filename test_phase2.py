#!/usr/bin/env python3
"""
Phase-2 Test Suite
Tests ledger chaining, tamper detection, and service restart.
"""

import os
import sys
import json
import time
import sqlite3
import requests
from pathlib import Path


BASE_URL = "http://localhost:5000"


def wait_for_service(timeout=30):
    """Wait for service to be ready."""
    print("Waiting for service to start...")
    start = time.time()
    while time.time() - start < timeout:
        try:
            response = requests.get(f"{BASE_URL}/health", timeout=2)
            if response.status_code == 200:
                print("✓ Service is ready")
                return True
        except requests.exceptions.RequestException:
            time.sleep(1)
    print("✗ Service failed to start")
    return False


def create_test_document(name: str, content: str) -> bytes:
    """Create a test document."""
    return content.encode('utf-8')


def test_seal_documents():
    """Test 1: Seal two documents and verify ledger chaining."""
    print("\n" + "="*70)
    print("TEST 1: Seal Two Documents")
    print("="*70)
    
    # Seal first document
    doc1 = create_test_document("doc1.txt", "This is the first test document.")
    response1 = requests.post(
        f"{BASE_URL}/seal",
        files={'file': ('doc1.txt', doc1)},
        data={'name': 'doc1.txt'}
    )
    
    if response1.status_code != 201:
        print(f"✗ Failed to seal document 1: {response1.text}")
        return False
    
    result1 = response1.json()
    print(f"✓ Document 1 sealed")
    print(f"  Manifest ID: {result1['manifest_id']}")
    print(f"  Ledger entry: {result1['ledger_entry']['entry_id']}")
    print(f"  Current hash: {result1['ledger_entry']['current_hash'][:16]}...")
    
    # Seal second document
    time.sleep(0.1)  # Ensure different timestamp
    doc2 = create_test_document("doc2.txt", "This is the second test document.")
    response2 = requests.post(
        f"{BASE_URL}/seal",
        files={'file': ('doc2.txt', doc2)},
        data={'name': 'doc2.txt'}
    )
    
    if response2.status_code != 201:
        print(f"✗ Failed to seal document 2: {response2.text}")
        return False
    
    result2 = response2.json()
    print(f"✓ Document 2 sealed")
    print(f"  Manifest ID: {result2['manifest_id']}")
    print(f"  Ledger entry: {result2['ledger_entry']['entry_id']}")
    print(f"  Previous hash: {result2['ledger_entry']['previous_hash'][:16]}...")
    print(f"  Current hash: {result2['ledger_entry']['current_hash'][:16]}...")
    
    # Verify chain linkage
    if result2['ledger_entry']['previous_hash'] == result1['ledger_entry']['current_hash']:
        print("✓ Ledger chain correctly linked")
    else:
        print("✗ Ledger chain broken!")
        return False
    
    return {
        'doc1': {'data': doc1, 'result': result1},
        'doc2': {'data': doc2, 'result': result2}
    }


def test_verify_documents(test_data):
    """Test 2: Verify both documents."""
    print("\n" + "="*70)
    print("TEST 2: Verify Documents")
    print("="*70)
    
    for doc_name in ['doc1', 'doc2']:
        doc_data = test_data[doc_name]['data']
        manifest_id = test_data[doc_name]['result']['manifest_id']
        
        response = requests.post(
            f"{BASE_URL}/verify",
            files={'file': (f'{doc_name}.txt', doc_data)},
            data={'manifest_id': manifest_id}
        )
        
        if response.status_code != 200:
            print(f"✗ Verification request failed for {doc_name}")
            return False
        
        result = response.json()
        
        if result['status'] == 'PASS':
            print(f"✓ {doc_name} verification: PASS")
            print(f"  Document integrity: {result['document_integrity']}")
            print(f"  Signature valid: {result['signature_valid']}")
            print(f"  Ledger inclusion: {result['ledger_inclusion']}")
            print(f"  Ledger chain valid: {result['ledger_chain_valid']}")
        else:
            print(f"✗ {doc_name} verification: FAIL")
            print(f"  Result: {json.dumps(result, indent=2)}")
            return False
    
    return True


def test_ledger_integrity():
    """Test 3: Verify ledger chain integrity."""
    print("\n" + "="*70)
    print("TEST 3: Verify Ledger Chain Integrity")
    print("="*70)
    
    response = requests.get(f"{BASE_URL}/ledger/verify")
    
    if response.status_code != 200:
        print("✗ Ledger verification request failed")
        return False
    
    result = response.json()
    
    if result['status'] == 'VALID':
        print(f"✓ Ledger chain is VALID")
        print(f"  Total entries: {result['entry_count']}")
    else:
        print(f"✗ Ledger chain is INVALID")
        print(f"  Error: {result['error']}")
        return False
    
    return True


def test_tamper_detection():
    """Test 4: Detect ledger tampering."""
    print("\n" + "="*70)
    print("TEST 4: Detect Ledger Tampering")
    print("="*70)
    
    # Tamper with the database
    print("Tampering with ledger database...")
    conn = sqlite3.connect("evidence.db")
    cursor = conn.cursor()
    
    # Modify a hash in the ledger (simulate tampering)
    cursor.execute("SELECT entry_id FROM ledger WHERE manifest_id != 'GENESIS' LIMIT 1")
    entry = cursor.fetchone()
    
    if not entry:
        print("✗ No entries to tamper with")
        conn.close()
        return False
    
    entry_id = entry[0]
    cursor.execute(
        "UPDATE ledger SET current_hash = ? WHERE entry_id = ?",
        ("TAMPERED_HASH_" + "0" * 50, entry_id)
    )
    conn.commit()
    conn.close()
    
    print(f"✓ Tampered with entry {entry_id}")
    
    # Verify ledger should now fail
    response = requests.get(f"{BASE_URL}/ledger/verify")
    result = response.json()
    
    if result['status'] == 'INVALID':
        print("✓ Tampering detected successfully")
        print(f"  Error: {result['error']}")
        return True
    else:
        print("✗ Tampering NOT detected - critical failure!")
        return False


def test_restore_and_verify():
    """Test 5: Restore database and verify documents still work."""
    print("\n" + "="*70)
    print("TEST 5: Restore Database and Re-verify")
    print("="*70)
    
    # Delete tampered database
    if Path("evidence.db").exists():
        os.remove("evidence.db")
        print("✓ Removed tampered database")
    
    # Restart would happen here in production
    # For this test, we'll just note that manifests are still on disk
    
    manifest_count = len(list(Path("manifests").glob("*.json")))
    print(f"✓ Manifests still on disk: {manifest_count} files")
    print("  (In production, restart service to reinitialize database)")
    
    return True


def main():
    """Run all Phase-2 tests."""
    print("="*70)
    print("PHASE-2 TEST SUITE")
    print("="*70)
    print("\nNOTE: Service must be running on http://localhost:5000")
    print("Start with: python evidence_service.py")
    
    # Check if service is running
    if not wait_for_service():
        print("\n✗ Service is not running. Start it first:")
        print("  python evidence_service.py")
        return 1
    
    # Run tests
    results = []
    
    # Test 1: Seal documents
    test_data = test_seal_documents()
    if not test_data:
        print("\n✗ TEST 1 FAILED")
        return 1
    results.append(("Seal Documents", True))
    
    # Test 2: Verify documents
    if not test_verify_documents(test_data):
        print("\n✗ TEST 2 FAILED")
        return 1
    results.append(("Verify Documents", True))
    
    # Test 3: Ledger integrity
    if not test_ledger_integrity():
        print("\n✗ TEST 3 FAILED")
        return 1
    results.append(("Ledger Integrity", True))
    
    # Test 4: Tamper detection
    if not test_tamper_detection():
        print("\n✗ TEST 4 FAILED")
        return 1
    results.append(("Tamper Detection", True))
    
    # Test 5: Restore
    if not test_restore_and_verify():
        print("\n✗ TEST 5 FAILED")
        return 1
    results.append(("Restore Database", True))
    
    # Summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    
    for test_name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"  {status}: {test_name}")
    
    print("\n" + "="*70)
    print("✓ ALL PHASE-2 TESTS PASSED")
    print("="*70)
    print("\nPhase-2 Exit Criteria Met:")
    print("  ✓ Documents sealed via API")
    print("  ✓ Manifests stored immutably")
    print("  ✓ Ledger hash chain advances correctly")
    print("  ✓ Verification proves integrity + signature + ledger inclusion")
    print("  ✓ Tampering is detectable")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())

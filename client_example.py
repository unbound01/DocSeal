#!/usr/bin/env python3
"""
Simple client example for Evidence Service.
Demonstrates sealing and verifying documents.
"""

import sys
import requests
from pathlib import Path


BASE_URL = "http://localhost:5000"


def seal_document(file_path: str, document_name: str = None):
    """
    Seal a document via the evidence service.
    
    Args:
        file_path: Path to document file
        document_name: Optional name (defaults to filename)
    
    Returns:
        Dict with seal result
    """
    path = Path(file_path)
    
    if not path.exists():
        print(f"Error: File not found: {file_path}")
        return None
    
    name = document_name or path.name
    
    print(f"Sealing document: {name}")
    
    with open(path, 'rb') as f:
        response = requests.post(
            f"{BASE_URL}/seal",
            files={'file': (name, f)},
            data={'name': name}
        )
    
    if response.status_code != 201:
        print(f"Error: Seal failed with status {response.status_code}")
        print(response.text)
        return None
    
    result = response.json()
    
    print(f"✓ Document sealed successfully")
    print(f"  Manifest ID: {result['manifest_id']}")
    print(f"  Document hash: {result['document_hash'][:32]}...")
    print(f"  Ledger entry: {result['ledger_entry']['entry_id']}")
    print(f"  Timestamp: {result['timestamp_anchor']['timestamp']}")
    
    return result


def verify_document(file_path: str, manifest_id: str):
    """
    Verify a document against its manifest.
    
    Args:
        file_path: Path to document file
        manifest_id: Manifest identifier
    
    Returns:
        Dict with verification result
    """
    path = Path(file_path)
    
    if not path.exists():
        print(f"Error: File not found: {file_path}")
        return None
    
    print(f"Verifying document: {path.name}")
    print(f"Against manifest: {manifest_id}")
    
    with open(path, 'rb') as f:
        response = requests.post(
            f"{BASE_URL}/verify",
            files={'file': (path.name, f)},
            data={'manifest_id': manifest_id}
        )
    
    if response.status_code != 200:
        print(f"Error: Verification failed with status {response.status_code}")
        print(response.text)
        return None
    
    result = response.json()
    
    print(f"\n{'='*60}")
    print(f"VERIFICATION RESULT: {result['status']}")
    print(f"{'='*60}")
    print(f"Document integrity:  {result['document_integrity']}")
    print(f"Signature valid:     {result['signature_valid']}")
    print(f"Ledger inclusion:    {result['ledger_inclusion']}")
    print(f"Ledger chain valid:  {result['ledger_chain_valid']}")
    
    if result.get('timestamp_reference'):
        ts = result['timestamp_reference']
        print(f"\nTimestamp Reference:")
        print(f"  Type: {ts.get('type', 'N/A')}")
        print(f"  Time: {ts.get('timestamp', 'N/A')}")
    
    return result


def get_manifest(manifest_id: str):
    """
    Retrieve a manifest by ID.
    
    Args:
        manifest_id: Manifest identifier
    
    Returns:
        Dict with manifest content
    """
    print(f"Retrieving manifest: {manifest_id}")
    
    response = requests.get(f"{BASE_URL}/manifest/{manifest_id}")
    
    if response.status_code != 200:
        print(f"Error: Manifest not found")
        return None
    
    manifest = response.json()
    
    print(f"✓ Manifest retrieved")
    print(f"  Document: {manifest['document'].get('name', 'N/A')}")
    print(f"  Hash: {manifest['document']['hash'][:32]}...")
    print(f"  Algorithm: {manifest['algorithm']['signature']}")
    
    return manifest


def check_ledger():
    """Check ledger status."""
    print("Checking ledger status...")
    
    # Get latest entry
    response = requests.get(f"{BASE_URL}/ledger/latest")
    if response.status_code == 200:
        latest = response.json()
        print(f"✓ Latest ledger entry: {latest['entry_id']}")
        print(f"  Manifest: {latest['manifest_id']}")
        print(f"  Hash: {latest['current_hash'][:32]}...")
    
    # Verify chain
    response = requests.get(f"{BASE_URL}/ledger/verify")
    if response.status_code == 200:
        result = response.json()
        print(f"✓ Ledger chain: {result['status']}")
        print(f"  Total entries: {result['entry_count']}")


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Usage:")
        print("  Seal:   python client_example.py seal <file>")
        print("  Verify: python client_example.py verify <file> <manifest_id>")
        print("  Get:    python client_example.py get <manifest_id>")
        print("  Ledger: python client_example.py ledger")
        return 1
    
    command = sys.argv[1].lower()
    
    try:
        if command == "seal":
            if len(sys.argv) < 3:
                print("Usage: python client_example.py seal <file>")
                return 1
            
            result = seal_document(sys.argv[2])
            if result:
                print(f"\nSave this manifest ID for verification:")
                print(f"  {result['manifest_id']}")
                return 0
            return 1
        
        elif command == "verify":
            if len(sys.argv) < 4:
                print("Usage: python client_example.py verify <file> <manifest_id>")
                return 1
            
            result = verify_document(sys.argv[2], sys.argv[3])
            return 0 if result and result['status'] == 'PASS' else 1
        
        elif command == "get":
            if len(sys.argv) < 3:
                print("Usage: python client_example.py get <manifest_id>")
                return 1
            
            result = get_manifest(sys.argv[2])
            return 0 if result else 1
        
        elif command == "ledger":
            check_ledger()
            return 0
        
        else:
            print(f"Unknown command: {command}")
            return 1
    
    except requests.exceptions.ConnectionError:
        print("\nError: Cannot connect to evidence service")
        print("Make sure the service is running:")
        print("  python evidence_service.py")
        return 1
    except Exception as e:
        print(f"\nError: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())

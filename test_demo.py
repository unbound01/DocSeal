#!/usr/bin/env python3
"""
Demonstration and test script for the cryptographic sealing tool.
"""

import os
import sys
import json
import subprocess
from pathlib import Path


def run_command(cmd):
    """Execute a command and return the result."""
    print(f"\n$ {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    print(result.stdout, end='')
    if result.stderr:
        print(result.stderr, end='', file=sys.stderr)
    return result.returncode


def create_sample_document():
    """Create a sample PDF-like document for testing."""
    sample_path = Path("sample_document.pdf")
    with open(sample_path, 'wb') as f:
        # Create a minimal PDF structure
        content = b"""%PDF-1.4
1 0 obj
<< /Type /Catalog /Pages 2 0 R >>
endobj
2 0 obj
<< /Type /Pages /Kids [3 0 R] /Count 1 >>
endobj
3 0 obj
<< /Type /Page /Parent 2 0 R /Resources << /Font << /F1 << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> >> >> /MediaBox [0 0 612 792] /Contents 4 0 R >>
endobj
4 0 obj
<< /Length 44 >>
stream
BT
/F1 12 Tf
100 700 Td
(Sample Document) Tj
ET
endstream
endobj
xref
0 5
0000000000 65535 f 
0000000009 00000 n 
0000000058 00000 n 
0000000115 00000 n 
0000000317 00000 n 
trailer
<< /Size 5 /Root 1 0 R >>
startxref
410
%%EOF
"""
        f.write(content)
    print(f"Created sample document: {sample_path}")
    return sample_path


def main():
    """Run demonstration tests."""
    print("=" * 70)
    print("CRYPTOGRAPHIC SEALING TOOL - DEMONSTRATION")
    print("=" * 70)
    
    # Clean up any existing test files
    for f in ["sample_document.pdf", "evidence.json", "modified_document.pdf", "keypair.bin"]:
        if Path(f).exists():
            os.remove(f)
    
    # Test 1: Create sample document
    print("\n[TEST 1] Creating sample document...")
    sample_doc = create_sample_document()
    
    # Test 2: Seal the document
    print("\n[TEST 2] Sealing the document...")
    returncode = run_command([sys.executable, "crypto_seal.py", "seal", str(sample_doc), "evidence.json"])
    if returncode != 0:
        print("✗ Sealing failed!")
        return 1
    
    # Display the manifest
    print("\n[TEST 2a] Generated manifest content:")
    with open("evidence.json", 'r') as f:
        manifest = json.load(f)
        print(json.dumps(manifest, indent=2))
    
    # Test 3: Verify the sealed document (should PASS)
    print("\n[TEST 3] Verifying the original document (should PASS)...")
    returncode = run_command([sys.executable, "crypto_seal.py", "verify", str(sample_doc), "evidence.json"])
    if returncode != 0:
        print("✗ Verification should have passed!")
        return 1
    
    # Test 4: Modify the document
    print("\n[TEST 4] Modifying the document...")
    modified_doc = Path("modified_document.pdf")
    with open(sample_doc, 'rb') as f:
        content = f.read()
    # Change one byte in the document
    modified_content = content[:-10] + b'X' + content[-9:]
    with open(modified_doc, 'wb') as f:
        f.write(modified_content)
    print(f"Created modified document: {modified_doc}")
    
    # Test 5: Verify the modified document (should FAIL)
    print("\n[TEST 5] Verifying the modified document (should FAIL)...")
    returncode = run_command([sys.executable, "crypto_seal.py", "verify", str(modified_doc), "evidence.json"])
    if returncode == 0:
        print("✗ Verification should have failed!")
        return 1
    else:
        print("\n✓ Verification correctly failed for modified document")
    
    # Summary
    print("\n" + "=" * 70)
    print("DEMONSTRATION COMPLETE")
    print("=" * 70)
    print("\n✓ All tests passed:")
    print("  1. Document sealing works correctly")
    print("  2. Verification passes for unmodified documents")
    print("  3. Verification fails for modified documents")
    print("\nGenerated files:")
    print(f"  - {sample_doc} (original document)")
    print(f"  - evidence.json (detached signature manifest)")
    print(f"  - keypair.bin (ML-DSA keypair)")
    print(f"  - {modified_doc} (modified document for testing)")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""
Phase-2: Evidence Service with Append-Only Hash Ledger
Wraps Phase-1 crypto core with persistence and timestamp anchoring.
"""

import os
import sys
import json
import hashlib
import sqlite3
import base64
from pathlib import Path
from datetime import datetime, timezone
from typing import Optional, Dict, Tuple
from contextlib import contextmanager

from flask import Flask, request, jsonify, Response, send_from_directory
from flask_cors import CORS
import requests

# Import Phase-1 crypto core (immutable)
from crypto_seal import (
    compute_document_hash,
    load_or_generate_keypair,
    compute_key_identifier,
    HASH_ALGORITHM,
    SIGNATURE_ALGORITHM
)

try:
    from pqcrypto.sign.ml_dsa_65 import sign, verify
except ImportError:
    print("ERROR: pqcrypto library not found.", file=sys.stderr)
    print("Install with: pip install pqcrypto", file=sys.stderr)
    sys.exit(1)


# Configuration
DATABASE_PATH = "evidence.db"
MANIFEST_STORAGE = Path("manifests")
TIMESTAMP_AUTHORITY = os.getenv("TSA_URL", "http://timestamp.digicert.com")

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes


# ============================================================================
# DATABASE SCHEMA & MANAGEMENT
# ============================================================================

def init_database():
    """Initialize SQLite database with ledger and manifest tables."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # Ledger table: append-only hash chain
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ledger (
            entry_id INTEGER PRIMARY KEY AUTOINCREMENT,
            manifest_id TEXT NOT NULL UNIQUE,
            manifest_hash TEXT NOT NULL,
            previous_hash TEXT NOT NULL,
            current_hash TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    
    # Manifest metadata table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS manifests (
            manifest_id TEXT PRIMARY KEY,
            document_name TEXT NOT NULL,
            document_hash TEXT NOT NULL,
            signature TEXT NOT NULL,
            public_key_id TEXT NOT NULL,
            local_timestamp TEXT NOT NULL,
            external_timestamp TEXT,
            timestamp_proof TEXT,
            manifest_path TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    
    # Initialize genesis block if ledger is empty
    cursor.execute("SELECT COUNT(*) FROM ledger")
    if cursor.fetchone()[0] == 0:
        genesis_hash = hashlib.sha3_256(b"GENESIS_BLOCK").hexdigest()
        genesis_time = datetime.now(timezone.utc).isoformat()
        cursor.execute("""
            INSERT INTO ledger (manifest_id, manifest_hash, previous_hash, current_hash, timestamp, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, ("GENESIS", "0" * 64, "0" * 64, genesis_hash, genesis_time, genesis_time))
    
    conn.commit()
    conn.close()


@contextmanager
def get_db():
    """Context manager for database connections."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


# ============================================================================
# LEDGER OPERATIONS
# ============================================================================

def compute_ledger_hash(previous_hash: str, manifest_hash: str, timestamp: str) -> str:
    """
    Compute next ledger hash: H_n = SHA3-256(H_{n-1} || manifest_hash || timestamp)
    
    Args:
        previous_hash: Previous ledger entry hash
        manifest_hash: Hash of the manifest being added
        timestamp: ISO-8601 timestamp
        
    Returns:
        Hex-encoded SHA3-256 hash
    """
    data = f"{previous_hash}{manifest_hash}{timestamp}".encode('utf-8')
    return hashlib.sha3_256(data).hexdigest()


def get_latest_ledger_entry(conn: sqlite3.Connection) -> Optional[sqlite3.Row]:
    """Get the most recent ledger entry."""
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM ledger ORDER BY entry_id DESC LIMIT 1
    """)
    return cursor.fetchone()


def append_to_ledger(conn: sqlite3.Connection, manifest_id: str, manifest_hash: str) -> Dict:
    """
    Append new entry to the hash chain ledger.
    
    Args:
        conn: Database connection
        manifest_id: Unique manifest identifier
        manifest_hash: SHA3-256 hash of manifest content
        
    Returns:
        Dict with ledger entry details
    """
    # Get previous entry
    previous_entry = get_latest_ledger_entry(conn)
    previous_hash = previous_entry['current_hash']
    
    # Compute new hash
    timestamp = datetime.now(timezone.utc).isoformat()
    current_hash = compute_ledger_hash(previous_hash, manifest_hash, timestamp)
    
    # Insert new entry (append-only)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO ledger (manifest_id, manifest_hash, previous_hash, current_hash, timestamp, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (manifest_id, manifest_hash, previous_hash, current_hash, timestamp, timestamp))
    
    conn.commit()
    
    return {
        "entry_id": cursor.lastrowid,
        "manifest_id": manifest_id,
        "manifest_hash": manifest_hash,
        "previous_hash": previous_hash,
        "current_hash": current_hash,
        "timestamp": timestamp
    }


def verify_ledger_chain(conn: sqlite3.Connection) -> Tuple[bool, Optional[str]]:
    """
    Verify integrity of entire ledger chain.
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM ledger ORDER BY entry_id ASC")
    entries = cursor.fetchall()
    
    for i in range(1, len(entries)):
        current = entries[i]
        previous = entries[i - 1]
        
        # Verify chain linkage
        if current['previous_hash'] != previous['current_hash']:
            return False, f"Chain break at entry {current['entry_id']}: previous_hash mismatch"
        
        # Verify hash computation
        expected_hash = compute_ledger_hash(
            current['previous_hash'],
            current['manifest_hash'],
            current['timestamp']
        )
        
        if current['current_hash'] != expected_hash:
            return False, f"Hash mismatch at entry {current['entry_id']}: computed {expected_hash}, stored {current['current_hash']}"
    
    return True, None


# ============================================================================
# TIMESTAMP ANCHORING
# ============================================================================

def get_external_timestamp(data: bytes) -> Dict:
    """
    Get external timestamp anchor.
    Uses freetsa.org as free RFC-3161 timestamp authority.
    
    Args:
        data: Data to timestamp
        
    Returns:
        Dict with timestamp details
    """
    try:
        # Use freetsa.org (free RFC-3161 TSA)
        tsa_url = "https://freetsa.org/tsr"
        
        # Create timestamp request (simplified - production would use proper RFC-3161 format)
        data_hash = hashlib.sha3_256(data).hexdigest()
        
        # For MVP: store hash and request timestamp via HTTP
        response = requests.post(
            tsa_url,
            data=data,
            headers={'Content-Type': 'application/timestamp-query'},
            timeout=10
        )
        
        if response.status_code == 200:
            return {
                "type": "rfc3161-tsa",
                "authority": "freetsa.org",
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "data_hash": data_hash,
                "proof": base64.b64encode(response.content).decode('ascii')[:100] + "...",
                "status": "success"
            }
        else:
            # Fallback: use hash-based public anchor
            return get_fallback_timestamp(data_hash)
            
    except Exception as e:
        # Fallback on any error
        data_hash = hashlib.sha3_256(data).hexdigest()
        return get_fallback_timestamp(data_hash)


def get_fallback_timestamp(data_hash: str) -> Dict:
    """
    Fallback timestamp using public hash anchor.
    In production, this would post to a public ledger or send via email.
    """
    return {
        "type": "public-hash-anchor",
        "method": "local-record",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "data_hash": data_hash,
        "note": "Production should use external anchor (email/public-log)",
        "status": "fallback"
    }


# ============================================================================
# MANIFEST OPERATIONS
# ============================================================================

def compute_manifest_hash(manifest: Dict) -> str:
    """Compute SHA3-256 hash of manifest content."""
    # Serialize with sorted keys for determinism
    manifest_json = json.dumps(manifest, sort_keys=True, ensure_ascii=True)
    return hashlib.sha3_256(manifest_json.encode('utf-8')).hexdigest()


def generate_manifest_id() -> str:
    """Generate unique manifest ID."""
    timestamp = datetime.now(timezone.utc).isoformat()
    random_data = os.urandom(16)
    combined = f"{timestamp}{random_data.hex()}".encode('utf-8')
    return hashlib.sha3_256(combined).hexdigest()[:32]


def store_manifest(manifest_id: str, manifest: Dict) -> Path:
    """Store manifest to filesystem."""
    MANIFEST_STORAGE.mkdir(exist_ok=True)
    manifest_path = MANIFEST_STORAGE / f"{manifest_id}.json"
    
    with open(manifest_path, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, indent=2, sort_keys=True, ensure_ascii=True)
        f.write('\n')
    
    return manifest_path


def load_manifest(manifest_id: str) -> Optional[Dict]:
    """Load manifest from filesystem."""
    manifest_path = MANIFEST_STORAGE / f"{manifest_id}.json"
    
    if not manifest_path.exists():
        return None
    
    with open(manifest_path, 'r', encoding='utf-8') as f:
        return json.load(f)


# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.route('/seal', methods=['POST'])
def seal_document():
    """
    Seal a document and add to ledger.
    
    Request:
        - file: document file (multipart/form-data)
        - name: document name (optional)
    
    Response:
        - manifest_id
        - manifest_hash
        - ledger_entry
        - timestamp_anchor
    """
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400
    
    file = request.files['file']
    document_name = request.form.get('name', file.filename or 'unknown')
    
    # Read document data
    document_data = file.read()
    
    # Phase-1: Compute hash and sign
    doc_hash = hashlib.sha3_256(document_data).digest()
    public_key, secret_key = load_or_generate_keypair()
    signature = sign(secret_key, doc_hash)
    
    # Create manifest (Phase-1 format)
    manifest = {
        "algorithm": {
            "hash": HASH_ALGORITHM,
            "signature": SIGNATURE_ALGORITHM
        },
        "document": {
            "name": document_name,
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
    
    # Get external timestamp anchor
    manifest_bytes = json.dumps(manifest, sort_keys=True).encode('utf-8')
    timestamp_anchor = get_external_timestamp(manifest_bytes)
    manifest["timestamp"]["external_anchor"] = timestamp_anchor
    
    # Generate manifest ID and hash
    manifest_id = generate_manifest_id()
    manifest_hash = compute_manifest_hash(manifest)
    
    # Store manifest
    manifest_path = store_manifest(manifest_id, manifest)
    
    # Add to database and ledger
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO manifests (
                manifest_id, document_name, document_hash, signature,
                public_key_id, local_timestamp, external_timestamp,
                timestamp_proof, manifest_path, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            manifest_id,
            document_name,
            manifest["document"]["hash"],
            manifest["signature"]["value"],
            manifest["signature"]["public_key_id"],
            manifest["timestamp"]["value"],
            timestamp_anchor.get("timestamp"),
            json.dumps(timestamp_anchor),
            str(manifest_path),
            datetime.now(timezone.utc).isoformat()
        ))
        
        # Append to ledger
        ledger_entry = append_to_ledger(conn, manifest_id, manifest_hash)
    
    return jsonify({
        "status": "sealed",
        "manifest_id": manifest_id,
        "manifest_hash": manifest_hash,
        "document_hash": manifest["document"]["hash"],
        "ledger_entry": ledger_entry,
        "timestamp_anchor": timestamp_anchor
    }), 201


@app.route('/verify', methods=['POST'])
def verify_document():
    """
    Verify a document against its manifest.
    
    Request:
        - file: document file
        - manifest_id: manifest identifier
    
    Response:
        - document_integrity: PASS/FAIL
        - signature_valid: PASS/FAIL
        - ledger_inclusion: PASS/FAIL
        - ledger_chain_valid: PASS/FAIL
        - timestamp_reference: external timestamp info
    """
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400
    
    manifest_id = request.form.get('manifest_id')
    if not manifest_id:
        return jsonify({"error": "No manifest_id provided"}), 400
    
    # Load manifest
    manifest = load_manifest(manifest_id)
    if not manifest:
        return jsonify({"error": "Manifest not found"}), 404
    
    # Read document
    file = request.files['file']
    document_data = file.read()
    
    # Phase-1: Verify hash
    current_hash = hashlib.sha3_256(document_data).digest()
    expected_hash = base64.b64decode(manifest["document"]["hash"])
    hash_match = (current_hash == expected_hash)
    
    # Phase-1: Verify signature
    public_key, _ = load_or_generate_keypair()
    signature = base64.b64decode(manifest["signature"]["value"])
    
    signature_valid = False
    try:
        verify(public_key, current_hash, signature)
        signature_valid = True
    except ValueError:
        signature_valid = False
    
    # Phase-2: Verify ledger inclusion
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM ledger WHERE manifest_id = ?", (manifest_id,))
        ledger_entry = cursor.fetchone()
        
        ledger_inclusion = ledger_entry is not None
        
        # Verify ledger chain integrity
        chain_valid, chain_error = verify_ledger_chain(conn)
    
    # Extract timestamp info
    timestamp_ref = manifest.get("timestamp", {}).get("external_anchor", {})
    
    # Overall result
    overall_pass = hash_match and signature_valid and ledger_inclusion and chain_valid
    
    return jsonify({
        "status": "PASS" if overall_pass else "FAIL",
        "document_integrity": "PASS" if hash_match else "FAIL",
        "signature_valid": "PASS" if signature_valid else "FAIL",
        "ledger_inclusion": "PASS" if ledger_inclusion else "FAIL",
        "ledger_chain_valid": "PASS" if chain_valid else "FAIL",
        "ledger_chain_error": chain_error,
        "timestamp_reference": timestamp_ref,
        "manifest_id": manifest_id
    }), 200


@app.route('/manifest/<manifest_id>', methods=['GET'])
def get_manifest(manifest_id: str):
    """Retrieve a manifest by ID."""
    manifest = load_manifest(manifest_id)
    
    if not manifest:
        return jsonify({"error": "Manifest not found"}), 404
    
    return jsonify(manifest), 200


@app.route('/ledger/latest', methods=['GET'])
def get_latest_ledger():
    """Get the latest ledger entry."""
    with get_db() as conn:
        latest = get_latest_ledger_entry(conn)
        
        if not latest:
            return jsonify({"error": "Ledger is empty"}), 404
        
        return jsonify({
            "entry_id": latest['entry_id'],
            "manifest_id": latest['manifest_id'],
            "manifest_hash": latest['manifest_hash'],
            "previous_hash": latest['previous_hash'],
            "current_hash": latest['current_hash'],
            "timestamp": latest['timestamp']
        }), 200


@app.route('/ledger/verify', methods=['GET'])
def verify_ledger():
    """Verify integrity of entire ledger chain."""
    with get_db() as conn:
        is_valid, error = verify_ledger_chain(conn)
        
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) as count FROM ledger")
        entry_count = cursor.fetchone()['count']
        
        return jsonify({
            "status": "VALID" if is_valid else "INVALID",
            "entry_count": entry_count,
            "error": error
        }), 200


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "healthy", "service": "evidence-service"}), 200


@app.route('/')
def intro():
    """Serve the intro/landing page."""
    response = send_from_directory('static', 'intro.html')
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response


@app.route('/app')
def app_page():
    """Serve the main application UI."""
    response = send_from_directory('static', 'index.html')
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response


@app.route('/<path:path>')
def serve_static(path):
    """Serve static files."""
    response = send_from_directory('static', path)
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response


# ============================================================================
# MAIN
# ============================================================================

def main():
    """Initialize and run the service."""
    print("Initializing Evidence Service...")
    init_database()
    print(f"Database: {DATABASE_PATH}")
    print(f"Manifest storage: {MANIFEST_STORAGE}")
    print(f"Timestamp authority: {TIMESTAMP_AUTHORITY}")
    
    port = int(os.getenv("PORT", 5000))
    print(f"\nStarting server on port {port}")
    print("\nEndpoints:")
    print("  POST   /seal")
    print("  POST   /verify")
    print("  GET    /manifest/<id>")
    print("  GET    /ledger/latest")
    print("  GET    /ledger/verify")
    print("  GET    /health")
    
    app.run(host='0.0.0.0', port=port, debug=False)


if __name__ == "__main__":
    main()

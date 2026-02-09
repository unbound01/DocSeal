# Project Structure

```
evidence-sealing-service/
│
├── 📄 Core Application Files
│   ├── crypto_seal.py              # Phase-1: Cryptographic core (ML-DSA, SHA3-256)
│   ├── evidence_service.py         # Phase-2: REST API + Ledger service
│   └── requirements.txt            # Python dependencies
│
├── 🎨 Frontend
│   └── static/
│       ├── intro.html             # Landing page with animations
│       └── index.html             # Application UI
│
├── 📚 Documentation
│   └── docs/
│       ├── API_EXAMPLES.md        # API usage examples
│       ├── ARCHITECTURE.md        # System architecture
│       ├── DEPLOYMENT.md          # Production deployment guide
│       ├── DEPLOY_NOW.md          # Quick deployment steps
│       ├── DEMO_GUIDE.md          # Demo recording guide
│       ├── LEDGER_SCHEMA.md       # Hash chain structure
│       └── LINKEDIN_POST_TEMPLATES.md  # Social media templates
│
├── 🧪 Tests
│   └── tests/
│       └── test_service.py        # Basic test suite
│
├── 📦 Examples
│   └── examples/
│       ├── EXAMPLE_MANIFEST.json  # Sample evidence manifest
│       └── sample_document.pdf    # Test document
│
├── 🐳 Deployment
│   ├── Dockerfile                 # Container configuration
│   ├── docker-compose.yml         # Docker Compose setup
│   ├── Procfile                   # Heroku/Render deployment
│   └── runtime.txt                # Python version specification
│
├── 📋 Project Files
│   ├── README.md                  # Main documentation
│   ├── LICENSE                    # MIT License
│   ├── CONTRIBUTING.md            # Contribution guidelines
│   ├── .gitignore                 # Git ignore rules
│   └── PROJECT_STRUCTURE.md       # This file
│
└── 💾 Runtime Data (Generated, not in Git)
    ├── keypair.bin                # ML-DSA keypair (auto-generated)
    ├── evidence.db                # SQLite database
    └── manifests/                 # Stored evidence manifests
        └── *.json
```

## File Descriptions

### Core Files

- **crypto_seal.py**: Cryptographic core implementing ML-DSA-65 signatures and SHA3-256 hashing
- **evidence_service.py**: Flask REST API with append-only ledger and timestamp anchoring
- **requirements.txt**: All Python dependencies (pqcrypto, flask, flask-cors, requests, gunicorn)

### Frontend

- **static/intro.html**: Modern landing page with React-like animations
- **static/index.html**: Application interface for sealing and verifying documents

### Documentation

- **API_EXAMPLES.md**: Complete API reference with curl examples
- **ARCHITECTURE.md**: System design and component overview
- **DEPLOYMENT.md**: Production deployment instructions
- **DEPLOY_NOW.md**: Quick start deployment guide
- **DEMO_GUIDE.md**: Guide for recording demos and screenshots
- **LEDGER_SCHEMA.md**: Hash chain ledger structure
- **LINKEDIN_POST_TEMPLATES.md**: Social media post templates

### Tests

- **test_service.py**: Basic tests for hashing and keypair generation

### Examples

- **EXAMPLE_MANIFEST.json**: Sample evidence manifest
- **sample_document.pdf**: Test PDF for demonstrations

### Deployment

- **Dockerfile**: Container image configuration
- **docker-compose.yml**: Multi-container setup
- **Procfile**: Web service configuration for Render/Heroku
- **runtime.txt**: Python version specification

## Key Features by File

| File | Key Features |
|------|--------------|
| crypto_seal.py | ML-DSA-65, SHA3-256, Detached signatures |
| evidence_service.py | REST API, Hash ledger, Timestamps, CORS |
| intro.html | Animations, Parallax, Smooth scroll |
| index.html | File upload, Seal/Verify, Visual feedback |

## Data Flow

```
1. User uploads document → static/index.html
2. POST /seal → evidence_service.py
3. Hash + Sign → crypto_seal.py
4. Store in ledger → evidence.db
5. Save manifest → manifests/*.json
6. Return evidence ID → User
```

## Security Files

- **keypair.bin**: ML-DSA-65 keypair (1952 + 4032 bytes)
- **evidence.db**: SQLite database with ledger table
- **.gitignore**: Excludes sensitive files from Git

## Getting Started

1. Install: `pip install -r requirements.txt`
2. Run: `python evidence_service.py`
3. Visit: `http://localhost:5000`

## Deployment

See `docs/DEPLOY_NOW.md` for deployment instructions.

# ⚖️ Evidence Sealing Service

> Post-quantum cryptographic document authentication system with modern web interface

[![Python](https://img.shields.io/badge/Python-3.10-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.0-green.svg)](https://flask.palletsprojects.com/)
[![ML-DSA](https://img.shields.io/badge/Crypto-ML--DSA--65-red.svg)](https://csrc.nist.gov/Projects/post-quantum-cryptography)

## 🚀 Live Demo

**[Try it live →](https://your-app.onrender.com)** *(Update after deployment)*

![Evidence Sealing Service](https://via.placeholder.com/800x400/1a2332/d4af37?text=Evidence+Sealing+Service)

## ✨ Features

- 🔐 **Post-Quantum Secure** - ML-DSA-65 (NIST-standardized) cryptographic signatures
- 🔍 **Instant Tamper Detection** - Detects any modification, even a single byte
- 📋 **Append-Only Ledger** - Immutable hash chain for complete audit trail
- 🕐 **External Timestamps** - RFC-3161 timestamp anchoring
- ✅ **Four-Layer Verification** - Document integrity, signature, ledger, timestamp
- ⚡ **Production Ready** - Enterprise-grade architecture with modern UI

## 🎯 Use Cases

| Industry | Application |
|----------|-------------|
| ⚖️ Legal | Contracts, agreements, court evidence |
| 💼 Finance | Audit reports, financial statements |
| 🔬 Research | Papers, patents, prior art |
| 📜 Compliance | Regulatory filings, records |
| 🏛️ Government | Public records, official documents |
| 🎓 Education | Diplomas, certificates, transcripts |

## 🏗️ Architecture

```
evidence-sealing-service/
├── crypto_seal.py          # Phase-1: Cryptographic core
├── evidence_service.py     # Phase-2: REST API + Ledger
├── static/
│   ├── intro.html         # Landing page
│   └── index.html         # Application UI
├── docs/                  # Documentation
├── tests/                 # Test suite
├── examples/              # Sample files
├── requirements.txt       # Dependencies
├── Dockerfile            # Container config
└── Procfile              # Deployment config
```

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- pip

### Installation

```bash
# Clone repository
git clone https://github.com/YOUR_USERNAME/evidence-sealing-service.git
cd evidence-sealing-service

# Install dependencies
pip install -r requirements.txt

# Run service
python evidence_service.py
```

Visit: **http://localhost:5000**

### Docker

```bash
# Build and run
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

## 📡 API Usage

### Seal Document

```bash
curl -X POST http://localhost:5000/seal \
  -F "document=@contract.pdf"
```

**Response:**
```json
{
  "status": "success",
  "evidence_id": "abc123...",
  "manifest": {
    "algorithm": {
      "hash": "SHA3-256",
      "signature": "ML-DSA-65"
    },
    "document": {
      "hash": "..."
    },
    "signature": {
      "value": "..."
    }
  }
}
```

### Verify Document

```bash
curl -X POST http://localhost:5000/verify \
  -F "document=@contract.pdf" \
  -F "manifest=@evidence.json"
```

**Response:**
```json
{
  "status": "verified",
  "checks": {
    "document_integrity": true,
    "signature_valid": true,
    "ledger_inclusion": true,
    "timestamp_valid": true
  }
}
```

See [API Documentation](docs/API_EXAMPLES.md) for more examples.

## 🔒 Security

### Cryptographic Algorithms

| Component | Algorithm | Standard |
|-----------|-----------|----------|
| Hash | SHA3-256 | FIPS 202 |
| Signature | ML-DSA-65 | NIST PQC |
| Ledger | Hash Chain | Custom |
| Timestamp | RFC-3161 | IETF |

### Security Properties

- ✅ Post-quantum resistant (secure against quantum computers)
- ✅ Collision-resistant hashing (256-bit security)
- ✅ Detached signatures (documents never modified)
- ✅ Deterministic verification (reproducible results)
- ✅ Complete audit trail (immutable ledger)

## 🛠️ Tech Stack

**Backend:**
- Python 3.10
- Flask (Web framework)
- pqcrypto (Post-quantum cryptography)
- SQLite (Database)

**Frontend:**
- HTML5, CSS3
- Vanilla JavaScript
- Modern animations & interactions

**Deployment:**
- Docker & Docker Compose
- Gunicorn (WSGI server)
- Render/Railway/Fly.io ready

## 📚 Documentation

- [API Examples](docs/API_EXAMPLES.md) - Complete API reference
- [Architecture](docs/ARCHITECTURE.md) - System design
- [Deployment](docs/DEPLOYMENT.md) - Production deployment guide
- [Ledger Schema](docs/LEDGER_SCHEMA.md) - Hash chain structure
- [Demo Guide](docs/DEMO_GUIDE.md) - Recording demos
- [LinkedIn Templates](docs/LINKEDIN_POST_TEMPLATES.md) - Social media posts

## � Testing

```bash
# Run tests
python tests/test_service.py

# Test seal operation
python crypto_seal.py seal examples/sample_document.pdf test_evidence.json

# Test verify operation
python crypto_seal.py verify examples/sample_document.pdf test_evidence.json
```

## � Deployment

### Quick Deploy (Render.com)

1. Fork this repository
2. Go to [Render.com](https://render.com)
3. Create new Web Service
4. Connect your repository
5. Deploy automatically

See [Deployment Guide](docs/DEPLOY_NOW.md) for detailed instructions.

### Environment Variables

```bash
PORT=5000                                    # Server port
DATABASE_PATH=evidence.db                    # Database file
MANIFEST_STORAGE=manifests                   # Manifest directory
TSA_URL=http://timestamp.digicert.com       # Timestamp authority
```

## 🤝 Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing`)
5. Open a Pull Request

## � License

MIT License - see [LICENSE](LICENSE) file for details

## 👤 Author

**Your Name**

- 🌐 Website: [yourwebsite.com](https://yourwebsite.com)
- 💼 LinkedIn: [Your Profile](https://linkedin.com/in/yourprofile)
- 🐙 GitHub: [@yourusername](https://github.com/yourusername)

## 🙏 Acknowledgments

- NIST for ML-DSA (Dilithium) standardization
- pqcrypto library maintainers
- Flask and Python communities
- Open source contributors

## 📊 Project Phases

- ✅ **Phase 1**: Cryptographic Core (ML-DSA, SHA3-256, Detached Signatures)
- ✅ **Phase 2**: Evidence Service (REST API, Ledger, Timestamps)
- ✅ **Phase 3**: Web Interface (Modern UI, Animations, Responsive)
- 🚀 **Phase 4**: Production Deployment (In Progress)

## 🌟 Star History

If you find this project useful, please consider giving it a star! ⭐

---

**Built with post-quantum cryptography for long-term security** 🔐

*Protecting your documents today and in the quantum future*

# Deployment Guide

## Prerequisites

- Python 3.8+
- Docker (optional, for containerized deployment)

## Local Deployment

### 1. Install Dependencies

```bash
pip install -r requirements-phase2.txt
```

### 2. Initialize Service

```bash
python evidence_service.py
```

The service will:
- Initialize SQLite database (`evidence.db`)
- Create manifest storage directory (`manifests/`)
- Generate ML-DSA keypair if not exists (`keypair.bin`)
- Start HTTP server on `http://localhost:5000`

### 3. Verify Service

```bash
curl http://localhost:5000/health
```

Expected response:
```json
{"status": "healthy", "service": "evidence-service"}
```

---

## Docker Deployment

### 1. Build Image

```bash
docker build -t evidence-service .
```

### 2. Run Container

```bash
docker run -d \
  -p 5000:5000 \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/keypair.bin:/app/keypair.bin \
  --name evidence-service \
  evidence-service
```

### 3. Using Docker Compose

```bash
docker-compose up -d
```

This will:
- Build the image
- Start the service
- Mount data directory for persistence
- Mount keypair for consistent signing

### 4. View Logs

```bash
docker-compose logs -f
```

### 5. Stop Service

```bash
docker-compose down
```

---

## Production Deployment

### Security Considerations

1. **Keypair Protection**
   - Store `keypair.bin` securely
   - Use file permissions: `chmod 600 keypair.bin`
   - Consider HSM for production keys

2. **Database Security**
   - Use PostgreSQL instead of SQLite for production
   - Enable database encryption
   - Regular backups with integrity checks

3. **Network Security**
   - Use HTTPS (TLS/SSL)
   - Add authentication (JWT, API keys)
   - Rate limiting
   - Firewall rules

4. **Manifest Storage**
   - Use S3-compatible storage for scalability
   - Enable versioning
   - Immutable storage policies

### PostgreSQL Configuration

Update `evidence_service.py` to use PostgreSQL:

```python
import psycopg2

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:pass@localhost/evidence")

def get_db():
    conn = psycopg2.connect(DATABASE_URL)
    conn.row_factory = psycopg2.extras.RealDictCursor
    return conn
```

### Environment Variables

```bash
export DATABASE_URL="postgresql://user:pass@localhost/evidence"
export MANIFEST_STORAGE="/mnt/evidence/manifests"
export TSA_URL="https://freetsa.org/tsr"
export FLASK_ENV="production"
```

### Systemd Service (Linux)

Create `/etc/systemd/system/evidence-service.service`:

```ini
[Unit]
Description=Evidence Service
After=network.target

[Service]
Type=simple
User=evidence
WorkingDirectory=/opt/evidence-service
Environment="DATABASE_URL=postgresql://user:pass@localhost/evidence"
ExecStart=/usr/bin/python3 /opt/evidence-service/evidence_service.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable evidence-service
sudo systemctl start evidence-service
sudo systemctl status evidence-service
```

---

## Backup & Recovery

### Backup Strategy

1. **Database Backup**
   ```bash
   sqlite3 evidence.db ".backup evidence_backup.db"
   ```

2. **Manifest Backup**
   ```bash
   tar -czf manifests_backup.tar.gz manifests/
   ```

3. **Keypair Backup**
   ```bash
   cp keypair.bin keypair_backup.bin
   chmod 600 keypair_backup.bin
   ```

### Recovery

1. Restore database
2. Restore manifests
3. Restore keypair
4. Verify ledger integrity:
   ```bash
   curl http://localhost:5000/ledger/verify
   ```

---

## Monitoring

### Health Check

```bash
curl http://localhost:5000/health
```

### Ledger Integrity Check

```bash
curl http://localhost:5000/ledger/verify
```

### Metrics to Monitor

- Request rate (seals/verifications per minute)
- Ledger entry count
- Manifest storage size
- Database size
- Response times
- Error rates

### Logging

Service logs include:
- Seal operations
- Verification results
- Ledger updates
- Errors and warnings

---

## Scaling Considerations

### Horizontal Scaling

- Use shared database (PostgreSQL)
- Use shared storage (S3)
- Load balancer for multiple instances
- Read replicas for verification endpoints

### Vertical Scaling

- Increase memory for larger documents
- Faster CPU for cryptographic operations
- SSD storage for database

---

## Troubleshooting

### Service Won't Start

1. Check dependencies:
   ```bash
   pip install -r requirements-phase2.txt
   ```

2. Check keypair:
   ```bash
   ls -la keypair.bin
   ```

3. Check database:
   ```bash
   sqlite3 evidence.db ".tables"
   ```

### Ledger Chain Invalid

1. Check for database corruption
2. Restore from backup
3. Verify no manual database modifications

### Verification Fails

1. Check manifest exists:
   ```bash
   curl http://localhost:5000/manifest/{id}
   ```

2. Check ledger inclusion:
   ```bash
   curl http://localhost:5000/ledger/verify
   ```

3. Verify keypair matches:
   - Public key ID in manifest must match current keypair

---

## Maintenance

### Regular Tasks

1. **Daily**
   - Monitor health endpoint
   - Check error logs
   - Verify ledger integrity

2. **Weekly**
   - Backup database and manifests
   - Review storage usage
   - Check timestamp authority availability

3. **Monthly**
   - Test recovery procedures
   - Review security logs
   - Update dependencies (with testing)

### Database Maintenance

```bash
# SQLite vacuum (reclaim space)
sqlite3 evidence.db "VACUUM;"

# Check integrity
sqlite3 evidence.db "PRAGMA integrity_check;"
```

---

## Performance Tuning

### SQLite Optimization

```sql
PRAGMA journal_mode = WAL;
PRAGMA synchronous = NORMAL;
PRAGMA cache_size = 10000;
PRAGMA temp_store = MEMORY;
```

### Flask Configuration

```python
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max file size
```

---

## Compliance & Auditing

### Audit Trail

The ledger provides complete audit trail:
- Every seal operation recorded
- Immutable hash chain
- Timestamp references
- No deletions or updates

### Export Audit Log

```bash
sqlite3 evidence.db "SELECT * FROM ledger ORDER BY entry_id" > audit_log.csv
```

### Compliance Reports

Generate reports showing:
- Total documents sealed
- Verification success rate
- Ledger integrity status
- Timestamp authority usage

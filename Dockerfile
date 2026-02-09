FROM python:3.10-slim

WORKDIR /app

# Install dependencies
COPY requirements-phase2.txt .
RUN pip install --no-cache-dir -r requirements-phase2.txt

# Copy application files
COPY crypto_seal.py .
COPY evidence_service.py .

# Create directories for data persistence
RUN mkdir -p /app/data/manifests

# Set environment variables
ENV DATABASE_PATH=/app/data/evidence.db
ENV MANIFEST_STORAGE=/app/data/manifests

# Expose port
EXPOSE 5000

# Run service
CMD ["python", "evidence_service.py"]

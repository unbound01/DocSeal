FROM python:3.10-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY crypto_seal.py .
COPY evidence_service.py .
COPY static/ ./static/

# Create directories for data persistence
RUN mkdir -p /app/data/manifests

# Set environment variables
ENV DATABASE_PATH=/app/data/evidence.db
ENV MANIFEST_STORAGE=/app/data/manifests

# Expose port
EXPOSE 5000

# Run service
CMD ["gunicorn", "evidence_service:app", "--bind", "0.0.0.0:5000"]

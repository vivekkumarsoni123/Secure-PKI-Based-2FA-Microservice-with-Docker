# Multi-stage Dockerfile for 2FA Microservice

# Builder stage
FROM python:3.11-slim as builder

WORKDIR /app

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# Runtime stage
FROM python:3.11-slim

# Set timezone to UTC
ENV TZ=UTC
ENV PYTHONUNBUFFERED=1

# Install cron and timezone data
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    cron \
    tzdata \
    && rm -rf /var/lib/apt/lists/*

# Configure timezone
RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && \
    echo $TZ > /etc/timezone

# Create app user (optional, for better security)
RUN useradd -m -u 1000 appuser

# Set working directory
WORKDIR /app

# Copy Python packages from builder
COPY --from=builder /root/.local /home/appuser/.local

# Copy application code
COPY app/ ./app/
COPY scripts/ ./scripts/
COPY cron/ ./cron/
COPY student_private.pem student_public.pem instructor_public.pem ./

# Create data and cron directories
RUN mkdir -p /data /cron && \
    chown -R appuser:appuser /app /data /cron

# Install cron file (cron runs as root, but script runs as appuser)
RUN cp cron/2fa-cron /etc/cron.d/2fa-cron && \
    chmod 0644 /etc/cron.d/2fa-cron && \
    chmod +x scripts/log_2fa_cron.py && \
    # Ensure cron file has proper line endings
    sed -i 's/\r$//' /etc/cron.d/2fa-cron

# Update PATH for Python packages
ENV PATH=/home/appuser/.local/bin:$PATH

# Expose API port
EXPOSE 8080

# Copy entrypoint script
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

# Start cron and uvicorn (cron runs as root, uvicorn as appuser)
# Note: We stay as root to start cron, then switch to appuser for uvicorn
USER root

# Start cron and uvicorn
CMD ["/entrypoint.sh"]


#!/bin/sh
set -e

# Start cron daemon in background
cron

# Switch to appuser and start uvicorn (FastAPI) server
# Export PATH to include Python packages
export PATH=/home/appuser/.local/bin:$PATH
exec su appuser -c "cd /app && uvicorn app.main:app --host 0.0.0.0 --port 8080"


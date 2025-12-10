"""Configuration settings for the application."""
import os
from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).parent.parent
APP_DIR = BASE_DIR / "app"

# Key file paths
STUDENT_PRIVATE_KEY_PATH = BASE_DIR / "student_private.pem"
STUDENT_PUBLIC_KEY_PATH = BASE_DIR / "student_public.pem"
INSTRUCTOR_PUBLIC_KEY_PATH = BASE_DIR / "instructor_public.pem"

# Data paths (inside container)
DATA_DIR = Path("/data")
SEED_FILE_PATH = DATA_DIR / "seed.txt"

# Cron output path
CRON_DIR = Path("/cron")
CRON_OUTPUT_PATH = CRON_DIR / "last_code.txt"

# API settings
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", "8080"))

# Timezone
TZ = os.getenv("TZ", "UTC")



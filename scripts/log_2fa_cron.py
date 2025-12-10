#!/usr/bin/env python3
"""Cron script to log current TOTP code every minute."""
import sys
from datetime import datetime, timezone
from pathlib import Path

# Add parent directory to path to import app modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import SEED_FILE_PATH
from app.seed_storage import read_seed
from app.totp_utils import generate_totp_code

def main():
    """Main function to generate and log TOTP code."""
    try:
        # Check if seed file exists
        if not SEED_FILE_PATH.exists():
            print(f"ERROR: Seed file not found at {SEED_FILE_PATH}", file=sys.stderr)
            sys.exit(0)  # Exit gracefully, don't crash
        
        # Read seed
        hex_seed = read_seed()
        
        # Generate TOTP code
        code = generate_totp_code(hex_seed)
        
        # Get current UTC timestamp
        now = datetime.now(timezone.utc)
        timestamp = now.strftime("%Y-%m-%d %H:%M:%S")
        
        # Print to stdout (will be captured by cron)
        print(f"{timestamp} - 2FA Code: {code}")
        
    except Exception as e:
        print(f"ERROR: {str(e)}", file=sys.stderr)
        sys.exit(0)  # Exit gracefully

if __name__ == "__main__":
    main()



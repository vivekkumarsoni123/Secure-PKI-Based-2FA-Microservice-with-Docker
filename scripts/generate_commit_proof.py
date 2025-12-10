#!/usr/bin/env python3
"""Script to generate commit proof (sign commit hash and encrypt signature)."""
import base64
import subprocess
import sys
from pathlib import Path

# Add parent directory to path to import app modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import STUDENT_PRIVATE_KEY_PATH, INSTRUCTOR_PUBLIC_KEY_PATH
from app.crypto_utils import load_private_key, load_public_key, sign_message, encrypt_with_public_key

def get_latest_commit_hash() -> str:
    """Get the latest commit hash using git."""
    try:
        result = subprocess.run(
            ["git", "log", "-1", "--format=%H"],
            capture_output=True,
            text=True,
            check=True
        )
        commit_hash = result.stdout.strip()
        if not commit_hash:
            raise ValueError("Empty commit hash")
        return commit_hash
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Failed to get commit hash: {str(e)}")
    except FileNotFoundError:
        raise RuntimeError("git command not found. Make sure git is installed and in PATH.")

def main():
    """Main function to generate commit proof."""
    try:
        # Get latest commit hash
        commit_hash = get_latest_commit_hash()
        print(f"Commit hash: {commit_hash}")
        
        # Load student private key
        if not STUDENT_PRIVATE_KEY_PATH.exists():
            print(f"ERROR: Student private key not found at {STUDENT_PRIVATE_KEY_PATH}", file=sys.stderr)
            sys.exit(1)
        
        private_key = load_private_key(str(STUDENT_PRIVATE_KEY_PATH))
        
        # Sign commit hash
        signature_bytes = sign_message(commit_hash, private_key)
        
        # Load instructor public key
        if not INSTRUCTOR_PUBLIC_KEY_PATH.exists():
            print(f"ERROR: Instructor public key not found at {INSTRUCTOR_PUBLIC_KEY_PATH}", file=sys.stderr)
            sys.exit(1)
        
        instructor_public_key = load_public_key(str(INSTRUCTOR_PUBLIC_KEY_PATH))
        
        # Encrypt signature
        encrypted_bytes = encrypt_with_public_key(signature_bytes, instructor_public_key)
        
        # Base64 encode
        encrypted_b64 = base64.b64encode(encrypted_bytes).decode("utf-8")
        
        # Print results
        print(f"\nBase64 encrypted signature:")
        print(encrypted_b64)
        
    except Exception as e:
        import traceback
        print(f"ERROR: {str(e)}", file=sys.stderr)
        print(f"Full traceback:", file=sys.stderr)
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()



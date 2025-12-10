#!/usr/bin/env python3
"""Script to request encrypted seed from instructor API."""
import json
import sys
from pathlib import Path
import requests

# TODO: Fill in these values before running
STUDENT_ID = "22MH1A05L8"  # Replace with your student ID
GITHUB_REPO_URL = "https://github.com/vivekkumarsoni123/Secure-PKI-Based-2FA-Microservice-with-Docker.git"  # Replace with your GitHub repo URL
API_URL = "https://eajeyq4r3zljoq4rpovy2nthda0vtjqf.lambda-url.ap-south-1.on.aws"

def load_public_key(key_path: str) -> str:
    """Load public key from PEM file and return as string."""
    with open(key_path, "r", encoding="utf-8") as f:
        return f.read().strip()

def main():
    """Main function to request encrypted seed."""
    base_dir = Path(__file__).parent.parent
    public_key_path = base_dir / "student_public.pem"
    output_path = base_dir / "encrypted_seed.txt"
    
    # Validate inputs
    if STUDENT_ID == "YOUR_STUDENT_ID" or GITHUB_REPO_URL == "YOUR_GITHUB_REPO_URL":
        print("ERROR: Please update STUDENT_ID and GITHUB_REPO_URL in the script", file=sys.stderr)
        sys.exit(1)
    
    # Check if public key exists
    if not public_key_path.exists():
        print(f"ERROR: Public key not found at {public_key_path}", file=sys.stderr)
        sys.exit(1)
    
    # Load public key
    try:
        public_key = load_public_key(str(public_key_path))
    except Exception as e:
        print(f"ERROR: Failed to load public key: {str(e)}", file=sys.stderr)
        sys.exit(1)
    
    # Prepare request payload
    payload = {
        "student_id": STUDENT_ID,
        "github_repo_url": GITHUB_REPO_URL,
        "public_key": public_key
    }
    
    # Send POST request
    try:
        print(f"Requesting encrypted seed from {API_URL}...")
        response = requests.post(API_URL, json=payload, timeout=30)
        response.raise_for_status()
        
        # Parse response
        data = response.json()
        
        if "encrypted_seed" not in data:
            print(f"ERROR: Response does not contain 'encrypted_seed': {data}", file=sys.stderr)
            sys.exit(1)
        
        encrypted_seed = data["encrypted_seed"]
        
        # Save to file
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(encrypted_seed)
        
        print(f"Success! Encrypted seed saved to {output_path}")
        
    except requests.exceptions.RequestException as e:
        print(f"ERROR: Request failed: {str(e)}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: {str(e)}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()



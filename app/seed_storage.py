"""Utilities for reading and writing the seed file."""
from pathlib import Path
from app.config import SEED_FILE_PATH


def seed_exists() -> bool:
    """Check if seed file exists."""
    return SEED_FILE_PATH.exists()


def read_seed() -> str:
    """
    Read hex seed from seed file.
    
    Returns:
        64-character hex string
        
    Raises:
        FileNotFoundError: If seed file doesn't exist
        ValueError: If seed file content is invalid
    """
    if not seed_exists():
        raise FileNotFoundError("Seed file does not exist")
    
    with open(SEED_FILE_PATH, "r", encoding="utf-8") as f:
        hex_seed = f.read().strip()
    
    # Validate
    if len(hex_seed) != 64:
        raise ValueError(f"Seed length is {len(hex_seed)}, expected 64")
    
    if not all(c in "0123456789abcdef" for c in hex_seed.lower()):
        raise ValueError("Seed contains non-hex characters")
    
    return hex_seed


def write_seed(hex_seed: str) -> None:
    """
    Write hex seed to seed file.
    
    Args:
        hex_seed: 64-character hex string
        
    Raises:
        ValueError: If seed is invalid
        OSError: If file write fails
    """
    # Validate
    if len(hex_seed) != 64:
        raise ValueError(f"Seed length is {len(hex_seed)}, expected 64")
    
    if not all(c in "0123456789abcdef" for c in hex_seed.lower()):
        raise ValueError("Seed contains non-hex characters")
    
    # Ensure directory exists
    SEED_FILE_PATH.parent.mkdir(parents=True, exist_ok=True)
    
    # Write seed
    with open(SEED_FILE_PATH, "w", encoding="utf-8") as f:
        f.write(hex_seed)



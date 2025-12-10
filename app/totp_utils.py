"""TOTP utilities for 2FA code generation and verification."""
import base64

import pyotp


def hex_to_base32(hex_seed: str) -> str:
    """
    Convert 64-character hex string to base32 string.

    Args:
        hex_seed: 64-character hexadecimal string

    Returns:
        Base32-encoded string (uppercase, padding included)
    """
    # Convert hex string to bytes (will raise ValueError if not valid hex)
    seed_bytes = bytes.fromhex(hex_seed)

    # Convert bytes to base32 (pyotp accepts uppercase base32)
    base32_seed = base64.b32encode(seed_bytes).decode("utf-8")

    return base32_seed


def generate_totp_code(hex_seed: str) -> str:
    """
    Generate current TOTP code from hex seed.

    Args:
        hex_seed: 64-character hexadecimal string

    Returns:
        6-digit TOTP code as string
    """
    base32_seed = hex_to_base32(hex_seed)

    # Create TOTP object with SHA-1 (default algorithm for TOTP)
    # pyotp 2.9.0 uses SHA-1 by default, so we don't need to specify digest
    totp = pyotp.TOTP(
        base32_seed,
        digits=6,
        interval=30,
    )

    return totp.now()


def verify_totp_code(hex_seed: str, code: str, valid_window: int = 1) -> bool:
    """
    Verify a TOTP code against the hex seed.

    Args:
        hex_seed: 64-character hexadecimal string
        code: TOTP code to verify (6-digit string)
        valid_window: Verification window in time steps (default: 1, meaning ±1 step = ±30s)

    Returns:
        True if code is valid, False otherwise
    """
    base32_seed = hex_to_base32(hex_seed)

    # Create TOTP object with SHA-1 (default algorithm for TOTP)
    # pyotp 2.9.0 uses SHA-1 by default, so we don't need to specify digest
    totp = pyotp.TOTP(
        base32_seed,
        digits=6,
        interval=30,
    )

    # totp.verify returns True/False. valid_window=1 checks current ±1 period.
    return bool(totp.verify(code, valid_window=valid_window))

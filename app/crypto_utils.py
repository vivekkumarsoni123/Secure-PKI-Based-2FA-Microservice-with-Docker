"""Cryptography utilities for RSA operations."""
import base64
import os
import re
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend


def load_private_key(key_path: str) -> rsa.RSAPrivateKey:
    """Load RSA private key from PEM file."""
    try:
        with open(key_path, "rb") as f:
            pem_data = f.read()
        
        # Check if file is a placeholder or invalid
        if b'Placeholder' in pem_data or not pem_data.strip().startswith(b'-----BEGIN'):
            raise ValueError(
                f"File '{key_path}' appears to be a placeholder or invalid PEM file. "
                "Please ensure you have the actual private key file."
            )
        
        # Handle UTF-16 encoding if present (Windows BOM)
        if pem_data.startswith(b'\xff\xfe') or pem_data.startswith(b'\xfe\xff'):
            # Try to decode as UTF-16 and re-encode
            try:
                text = pem_data.decode('utf-16')
                pem_data = text.encode('utf-8')
            except UnicodeDecodeError:
                pass  # If decode fails, try with original data
        
        # Normalize line endings (handle Windows CRLF -> LF)
        # This fixes "MalformedFraming" errors on Windows
        pem_data = pem_data.replace(b'\r\n', b'\n').replace(b'\r', b'\n')
        
        private_key = serialization.load_pem_private_key(
            pem_data,
            password=None
        )
        if not isinstance(private_key, rsa.RSAPrivateKey):
            raise ValueError("Key is not an RSA private key")
        return private_key
    except ValueError as e:
        # Re-raise ValueError as-is (includes our custom messages)
        raise
    except Exception as e:
        raise ValueError(f"Unable to load PEM file '{key_path}': {str(e)}") from e


def load_public_key(key_path: str) -> rsa.RSAPublicKey:
    """Load RSA public key from PEM file."""
    try:
        with open(key_path, "rb") as f:
            pem_data = f.read()
        
        # Check if file is a placeholder or invalid
        if b'Placeholder' in pem_data or not pem_data.strip().startswith(b'-----BEGIN'):
            raise ValueError(
                f"File '{key_path}' appears to be a placeholder or invalid PEM file. "
                "Please ensure you have the actual instructor public key file."
            )
        
        # Handle UTF-16 encoding if present (Windows BOM)
        if pem_data.startswith(b'\xff\xfe') or pem_data.startswith(b'\xfe\xff'):
            # Try to decode as UTF-16 and re-encode
            try:
                text = pem_data.decode('utf-16')
                pem_data = text.encode('utf-8')
            except UnicodeDecodeError:
                pass  # If decode fails, try with original data
        
        # Normalize line endings (handle Windows CRLF -> LF)
        # This fixes "MalformedFraming" errors on Windows
        pem_data = pem_data.replace(b'\r\n', b'\n').replace(b'\r', b'\n')
        
        public_key = serialization.load_pem_public_key(
            pem_data
        )
        if not isinstance(public_key, rsa.RSAPublicKey):
            raise ValueError("Key is not an RSA public key")
        return public_key
    except ValueError as e:
        # Re-raise ValueError as-is (includes our custom messages)
        raise
    except Exception as e:
        raise ValueError(f"Unable to load PEM file '{key_path}': {str(e)}") from e


def decrypt_seed(encrypted_seed_b64: str, private_key: rsa.RSAPrivateKey) -> str:
    """
    Decrypt the encrypted seed using RSA-OAEP-SHA256.
    
    Args:
        encrypted_seed_b64: Base64-encoded encrypted seed
        private_key: RSA private key
        
    Returns:
        64-character hex string
        
    Raises:
        ValueError: If decryption fails or validation fails
    """
    try:
        # Base64 decode
        encrypted_bytes = base64.b64decode(encrypted_seed_b64)
        
        # Decrypt using RSA-OAEP with SHA-256
        oaep_padding = padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
        
        decrypted_bytes = private_key.decrypt(encrypted_bytes, oaep_padding)
        
        # Decode to UTF-8 string
        hex_seed = decrypted_bytes.decode("utf-8")
        
        # Validate: length == 64 and only hex chars
        if len(hex_seed) != 64:
            raise ValueError(f"Decrypted seed length is {len(hex_seed)}, expected 64")
        
        if not re.match(r"^[0-9a-f]{64}$", hex_seed):
            raise ValueError("Decrypted seed contains non-hex characters")
        
        return hex_seed
        
    except Exception as e:
        raise ValueError(f"Decryption failed: {str(e)}")


def sign_message(message: str, private_key: rsa.RSAPrivateKey) -> bytes:
    """
    Sign a message using RSA-PSS-SHA256 with maximum salt length.
    
    Args:
        message: Message to sign (UTF-8 string)
        private_key: RSA private key
        
    Returns:
        Signature bytes
    """
    message_bytes = message.encode("utf-8")
    
    # Sign using RSA-PSS with SHA-256 and maximum salt length
    pss_padding = padding.PSS(
        mgf=padding.MGF1(algorithm=hashes.SHA256()),
        salt_length=padding.PSS.MAX_LENGTH
    )
    
    signature = private_key.sign(
        message_bytes,
        pss_padding,
        hashes.SHA256()
    )
    
    return signature


def encrypt_with_public_key(data: bytes, public_key: rsa.RSAPublicKey) -> bytes:
    """
    Encrypt data using hybrid encryption (AES-256-GCM + RSA-OAEP-SHA256).
    For large data that exceeds RSA encryption limits, uses AES for data
    encryption and RSA for key encryption.
    
    Args:
        data: Data bytes to encrypt
        public_key: RSA public key
    
    Returns:
        Encrypted ciphertext bytes (AES key encrypted with RSA, followed by IV, tag, and encrypted data)
    """
    # For RSA-4096 with OAEP-SHA256, max payload is ~446 bytes
    # If data is small enough, encrypt directly with RSA
    key_size_bytes = public_key.key_size // 8
    max_rsa_payload = key_size_bytes - 66  # OAEP-SHA256 overhead
    
    if len(data) <= max_rsa_payload:
        # Direct RSA encryption for small data
        oaep_padding = padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
        return public_key.encrypt(data, oaep_padding)
    
    # Hybrid encryption for large data
    # Generate random AES-256 key and IV
    aes_key = os.urandom(32)  # 256-bit key
    iv = os.urandom(12)  # 96-bit IV for GCM
    
    # Encrypt data with AES-256-GCM
    cipher = Cipher(
        algorithms.AES(aes_key),
        modes.GCM(iv),
        backend=default_backend()
    )
    encryptor = cipher.encryptor()
    ciphertext = encryptor.update(data) + encryptor.finalize()
    
    # Encrypt AES key with RSA-OAEP
    oaep_padding = padding.OAEP(
        mgf=padding.MGF1(algorithm=hashes.SHA256()),
        algorithm=hashes.SHA256(),
        label=None
    )
    encrypted_aes_key = public_key.encrypt(aes_key, oaep_padding)
    
    # Combine: encrypted AES key (512 bytes) + IV (12 bytes) + tag (16 bytes) + ciphertext
    return encrypted_aes_key + iv + encryptor.tag + ciphertext



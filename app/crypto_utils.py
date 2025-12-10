"""Cryptography utilities for RSA operations."""
import base64
import re
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.backends import default_backend


def load_private_key(key_path: str) -> rsa.RSAPrivateKey:
    """Load RSA private key from PEM file."""
    with open(key_path, "rb") as f:
        private_key = serialization.load_pem_private_key(
            f.read(),
            password=None,
            backend=default_backend()
        )
    if not isinstance(private_key, rsa.RSAPrivateKey):
        raise ValueError("Key is not an RSA private key")
    return private_key


def load_public_key(key_path: str) -> rsa.RSAPublicKey:
    """Load RSA public key from PEM file."""
    with open(key_path, "rb") as f:
        public_key = serialization.load_pem_public_key(
            f.read(),
            backend=default_backend()
        )
    if not isinstance(public_key, rsa.RSAPublicKey):
        raise ValueError("Key is not an RSA public key")
    return public_key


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
    Encrypt data using RSA-OAEP-SHA256.
    
    Args:
        data: Data bytes to encrypt
        public_key: RSA public key
        
    Returns:
        Encrypted ciphertext bytes
    """
    oaep_padding = padding.OAEP(
        mgf=padding.MGF1(algorithm=hashes.SHA256()),
        algorithm=hashes.SHA256(),
        label=None
    )
    
    encrypted_bytes = public_key.encrypt(data, oaep_padding)
    
    return encrypted_bytes



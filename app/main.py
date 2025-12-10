"""FastAPI application with 2FA endpoints."""
import time
from fastapi import FastAPI, HTTPException, status
from fastapi.responses import JSONResponse

from app.config import STUDENT_PRIVATE_KEY_PATH, SEED_FILE_PATH
from app.crypto_utils import load_private_key, decrypt_seed
from app.totp_utils import generate_totp_code, verify_totp_code
from app.seed_storage import seed_exists, read_seed, write_seed
from app.models import (
    DecryptSeedRequest,
    DecryptSeedResponse,
    ErrorResponse,
    Generate2FAResponse,
    Verify2FARequest,
    Verify2FAResponse
)
from app.logging_config import logger

app = FastAPI(
    title="2FA Microservice",
    description="Secure PKI-based 2FA microservice with TOTP",
    version="1.0.0"
)


@app.post("/decrypt-seed", response_model=DecryptSeedResponse, status_code=status.HTTP_200_OK)
async def decrypt_seed_endpoint(request: DecryptSeedRequest):
    """
    Decrypt the encrypted seed and save it to /data/seed.txt.
    
    Args:
        request: Request containing base64-encoded encrypted seed
        
    Returns:
        Success response
        
    Raises:
        HTTPException: If decryption or file operations fail
    """
    try:
        # Load private key
        private_key = load_private_key(str(STUDENT_PRIVATE_KEY_PATH))
        
        # Decrypt seed
        hex_seed = decrypt_seed(request.encrypted_seed, private_key)
        
        # Save to file
        write_seed(hex_seed)
        
        logger.info("Seed decrypted and saved successfully")
        
        return DecryptSeedResponse(status="ok")
        
    except Exception as e:
        logger.error(f"Decryption failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Decryption failed"
        )


@app.get("/generate-2fa", response_model=Generate2FAResponse, status_code=status.HTTP_200_OK)
async def generate_2fa_endpoint():
    """
    Generate current TOTP code and return it with validity window.
    
    Returns:
        TOTP code and seconds remaining in current window
        
    Raises:
        HTTPException: If seed file doesn't exist
    """
    try:
        # Check if seed exists
        if not seed_exists():
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Seed not decrypted yet"
            )
        
        # Read seed
        hex_seed = read_seed()
        
        # Generate TOTP code
        code = generate_totp_code(hex_seed)
        
        # Calculate seconds remaining in current 30s window
        current_time = int(time.time())
        valid_for = 30 - (current_time % 30)
        
        return Generate2FAResponse(code=code, valid_for=valid_for)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Generate 2FA failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate 2FA code: {str(e)}"
        )


@app.post("/verify-2fa", response_model=Verify2FAResponse, status_code=status.HTTP_200_OK)
async def verify_2fa_endpoint(request: Verify2FARequest):
    """
    Verify a TOTP code.
    
    Args:
        request: Request containing 6-digit TOTP code
        
    Returns:
        Verification result (valid: true/false)
        
    Raises:
        HTTPException: If code is missing or seed file doesn't exist
    """
    try:
        # Validate code presence
        if not request.code or len(request.code) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Missing code"
            )
        
        # Check if seed exists
        if not seed_exists():
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Seed not decrypted yet"
            )
        
        # Read seed
        hex_seed = read_seed()
        
        # Verify code
        is_valid = verify_totp_code(hex_seed, request.code, valid_window=1)
        
        return Verify2FAResponse(valid=is_valid)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Verify 2FA failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to verify 2FA code: {str(e)}"
        )


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}



"""Pydantic models for request/response schemas."""
from pydantic import BaseModel, Field


class DecryptSeedRequest(BaseModel):
    """Request model for /decrypt-seed endpoint."""
    encrypted_seed: str = Field(..., description="Base64-encoded encrypted seed")


class DecryptSeedResponse(BaseModel):
    """Response model for /decrypt-seed endpoint."""
    status: str = Field(default="ok", description="Status message")


class ErrorResponse(BaseModel):
    """Error response model."""
    error: str = Field(..., description="Error message")


class Generate2FAResponse(BaseModel):
    """Response model for /generate-2fa endpoint."""
    code: str = Field(..., description="6-digit TOTP code")
    valid_for: int = Field(..., description="Seconds remaining in current time window")


class Verify2FARequest(BaseModel):
    """Request model for /verify-2fa endpoint."""
    code: str = Field(..., description="6-digit TOTP code to verify")


class Verify2FAResponse(BaseModel):
    """Response model for /verify-2fa endpoint."""
    valid: bool = Field(..., description="Whether the code is valid")



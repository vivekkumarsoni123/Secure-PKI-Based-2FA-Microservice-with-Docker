# Quick Test Script for 2FA Microservice Endpoints
# Run this after: docker-compose up -d

Write-Host "=== Testing 2FA Microservice Endpoints ===" -ForegroundColor Green

# Check if container is running
Write-Host "`n1. Checking container status..." -ForegroundColor Yellow
$containerStatus = docker-compose ps 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ Docker Compose not available. Make sure Docker is running." -ForegroundColor Red
    exit 1
}
Write-Host $containerStatus

# Test health
Write-Host "`n2. Testing /health endpoint..." -ForegroundColor Yellow
try {
    $health = Invoke-RestMethod -Uri "http://localhost:8080/health" -TimeoutSec 5
    Write-Host "✓ Health check passed: $($health.status)" -ForegroundColor Green
} catch {
    Write-Host "✗ Health check failed. Is the container running?" -ForegroundColor Red
    Write-Host "  Try: docker-compose up -d" -ForegroundColor Yellow
    Write-Host "  Error: $_" -ForegroundColor Red
    exit 1
}

# Test decrypt-seed
Write-Host "`n3. Testing /decrypt-seed endpoint..." -ForegroundColor Yellow
if (Test-Path encrypted_seed.txt) {
    $encryptedSeed = (Get-Content encrypted_seed.txt -Raw).Trim()
    $body = @{ encrypted_seed = $encryptedSeed } | ConvertTo-Json
    try {
        $result = Invoke-RestMethod -Uri "http://localhost:8080/decrypt-seed" `
            -Method Post -ContentType "application/json" -Body $body
        Write-Host "✓ Seed decrypted successfully: $($result.status)" -ForegroundColor Green
    } catch {
        Write-Host "✗ Decrypt failed: $_" -ForegroundColor Red
        Write-Host "  Response: $($_.Exception.Response)" -ForegroundColor Yellow
    }
} else {
    Write-Host "⚠ encrypted_seed.txt not found!" -ForegroundColor Yellow
    Write-Host "  Run: python scripts/request_seed.py" -ForegroundColor Yellow
    Write-Host "  (Make sure to update STUDENT_ID and GITHUB_REPO_URL in the script first)" -ForegroundColor Yellow
}

# Test generate-2fa
Write-Host "`n4. Testing /generate-2fa endpoint..." -ForegroundColor Yellow
try {
    $result = Invoke-RestMethod -Uri "http://localhost:8080/generate-2fa"
    Write-Host "✓ Code generated: $($result.code) (valid for $($result.valid_for)s)" -ForegroundColor Green
    $testCode = $result.code
} catch {
    Write-Host "✗ Generate failed: $_" -ForegroundColor Red
    if ($_.Exception.Response.StatusCode -eq 500) {
        Write-Host "  Make sure you ran /decrypt-seed first!" -ForegroundColor Yellow
    }
    exit 1
}

# Test verify-2fa with valid code
Write-Host "`n5. Testing /verify-2fa endpoint (valid code)..." -ForegroundColor Yellow
$verifyBody = @{ code = $testCode } | ConvertTo-Json
try {
    $result = Invoke-RestMethod -Uri "http://localhost:8080/verify-2fa" `
        -Method Post -ContentType "application/json" -Body $verifyBody
    if ($result.valid) {
        Write-Host "✓ Code verified successfully: valid=$($result.valid)" -ForegroundColor Green
    } else {
        Write-Host "✗ Code verification failed: valid=$($result.valid)" -ForegroundColor Red
    }
} catch {
    Write-Host "✗ Verify failed: $_" -ForegroundColor Red
}

# Test verify-2fa with invalid code
Write-Host "`n6. Testing /verify-2fa endpoint (invalid code)..." -ForegroundColor Yellow
$invalidBody = @{ code = "000000" } | ConvertTo-Json
try {
    $result = Invoke-RestMethod -Uri "http://localhost:8080/verify-2fa" `
        -Method Post -ContentType "application/json" -Body $invalidBody
    if (-not $result.valid) {
        Write-Host "✓ Invalid code correctly rejected: valid=$($result.valid)" -ForegroundColor Green
    } else {
        Write-Host "✗ Invalid code was accepted (unexpected)" -ForegroundColor Red
    }
} catch {
    Write-Host "✗ Verify failed: $_" -ForegroundColor Red
}

Write-Host "`n=== Testing Complete ===" -ForegroundColor Green



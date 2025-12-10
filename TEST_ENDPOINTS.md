# Testing Guide for 3 API Endpoints

This guide shows you exactly how to test all 3 endpoints step by step.

## Prerequisites Check

Before testing, ensure you have:

1. ✅ **Docker and Docker Compose installed**
2. ✅ **instructor_public.pem** in project root (required for build)
3. ✅ **encrypted_seed.txt** (get it by running `python scripts/request_seed.py`)

## Step 1: Build and Start the Container

```bash
# Build the Docker image
docker-compose build

# Start the service
docker-compose up -d

# Check if it's running
docker-compose ps

# View logs to ensure it started correctly
docker-compose logs -f
```

**Expected output:** You should see the FastAPI server starting on port 8080.

## Step 2: Test Health Endpoint (Optional Check)

```bash
curl http://localhost:8080/health
```

**Expected response:**
```json
{"status":"healthy"}
```

## Step 3: Test Endpoint 1 - POST /decrypt-seed

This endpoint decrypts the encrypted seed and saves it to `/data/seed.txt`.

### On Windows (PowerShell):
```powershell
# Read encrypted seed from file
$encryptedSeed = Get-Content encrypted_seed.txt -Raw

# Send POST request
$body = @{
    encrypted_seed = $encryptedSeed.Trim()
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8080/decrypt-seed" `
    -Method Post `
    -ContentType "application/json" `
    -Body $body
```

### On Linux/Mac (bash):
```bash
curl -X POST http://localhost:8080/decrypt-seed \
  -H "Content-Type: application/json" \
  -d "{\"encrypted_seed\": \"$(cat encrypted_seed.txt | tr -d '\n')\"}"
```

### Using curl with file (alternative):
```bash
# Create a JSON file
echo "{\"encrypted_seed\": \"$(cat encrypted_seed.txt | tr -d '\n')\"}" > request.json

# Send request
curl -X POST http://localhost:8080/decrypt-seed \
  -H "Content-Type: application/json" \
  -d @request.json
```

**Expected response:**
```json
{"status":"ok"}
```

**If you get an error:**
- Check that `encrypted_seed.txt` exists and contains valid base64
- Check container logs: `docker-compose logs app`
- Verify the private key is correct

## Step 4: Test Endpoint 2 - GET /generate-2fa

This endpoint generates the current TOTP code.

### On Windows (PowerShell):
```powershell
Invoke-RestMethod -Uri "http://localhost:8080/generate-2fa" -Method Get
```

### On Linux/Mac (bash):
```bash
curl http://localhost:8080/generate-2fa
```

**Expected response:**
```json
{
  "code": "123456",
  "valid_for": 17
}
```

**Note:** The code changes every 30 seconds. The `valid_for` value shows seconds remaining in the current time window.

**If you get an error:**
- Make sure you ran `/decrypt-seed` first
- Check: `docker-compose exec app ls -la /data/seed.txt`
- Should return: seed file exists

## Step 5: Test Endpoint 3 - POST /verify-2fa

This endpoint verifies a TOTP code.

### First, get a valid code:
```bash
# On Windows PowerShell:
$response = Invoke-RestMethod -Uri "http://localhost:8080/generate-2fa"
$code = $response.code
Write-Host "Testing with code: $code"

# On Linux/Mac:
CODE=$(curl -s http://localhost:8080/generate-2fa | python3 -c "import sys, json; print(json.load(sys.stdin)['code'])")
echo "Testing with code: $CODE"
```

### Then verify it:

### On Windows (PowerShell):
```powershell
$body = @{
    code = $code
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8080/verify-2fa" `
    -Method Post `
    -ContentType "application/json" `
    -Body $body
```

### On Linux/Mac (bash):
```bash
curl -X POST http://localhost:8080/verify-2fa \
  -H "Content-Type: application/json" \
  -d "{\"code\": \"$CODE\"}"
```

**Expected response (valid code):**
```json
{"valid":true}
```

**Test with invalid code:**
```bash
curl -X POST http://localhost:8080/verify-2fa \
  -H "Content-Type: application/json" \
  -d '{"code": "000000"}'
```

**Expected response (invalid code):**
```json
{"valid":false}
```

## Complete Test Script (PowerShell)

Save this as `test_endpoints.ps1`:

```powershell
Write-Host "=== Testing 2FA Microservice Endpoints ===" -ForegroundColor Green

# Check if container is running
Write-Host "`n1. Checking container status..." -ForegroundColor Yellow
docker-compose ps

# Test health
Write-Host "`n2. Testing /health endpoint..." -ForegroundColor Yellow
try {
    $health = Invoke-RestMethod -Uri "http://localhost:8080/health"
    Write-Host "✓ Health check passed: $($health.status)" -ForegroundColor Green
} catch {
    Write-Host "✗ Health check failed: $_" -ForegroundColor Red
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
    }
} else {
    Write-Host "✗ encrypted_seed.txt not found!" -ForegroundColor Red
}

# Test generate-2fa
Write-Host "`n4. Testing /generate-2fa endpoint..." -ForegroundColor Yellow
try {
    $result = Invoke-RestMethod -Uri "http://localhost:8080/generate-2fa"
    Write-Host "✓ Code generated: $($result.code) (valid for $($result.valid_for)s)" -ForegroundColor Green
    $testCode = $result.code
} catch {
    Write-Host "✗ Generate failed: $_" -ForegroundColor Red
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
```

## Complete Test Script (Bash)

Save this as `test_endpoints.sh`:

```bash
#!/bin/bash

echo "=== Testing 2FA Microservice Endpoints ==="

# Check if container is running
echo -e "\n1. Checking container status..."
docker-compose ps

# Test health
echo -e "\n2. Testing /health endpoint..."
if curl -s http://localhost:8080/health | grep -q "healthy"; then
    echo "✓ Health check passed"
else
    echo "✗ Health check failed"
    exit 1
fi

# Test decrypt-seed
echo -e "\n3. Testing /decrypt-seed endpoint..."
if [ -f encrypted_seed.txt ]; then
    ENCRYPTED_SEED=$(cat encrypted_seed.txt | tr -d '\n')
    RESPONSE=$(curl -s -X POST http://localhost:8080/decrypt-seed \
        -H "Content-Type: application/json" \
        -d "{\"encrypted_seed\": \"$ENCRYPTED_SEED\"}")
    if echo "$RESPONSE" | grep -q "ok"; then
        echo "✓ Seed decrypted successfully"
    else
        echo "✗ Decrypt failed: $RESPONSE"
    fi
else
    echo "✗ encrypted_seed.txt not found!"
fi

# Test generate-2fa
echo -e "\n4. Testing /generate-2fa endpoint..."
RESPONSE=$(curl -s http://localhost:8080/generate-2fa)
CODE=$(echo "$RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin)['code'])" 2>/dev/null)
VALID_FOR=$(echo "$RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin)['valid_for'])" 2>/dev/null)

if [ -n "$CODE" ]; then
    echo "✓ Code generated: $CODE (valid for ${VALID_FOR}s)"
else
    echo "✗ Generate failed: $RESPONSE"
    exit 1
fi

# Test verify-2fa with valid code
echo -e "\n5. Testing /verify-2fa endpoint (valid code)..."
RESPONSE=$(curl -s -X POST http://localhost:8080/verify-2fa \
    -H "Content-Type: application/json" \
    -d "{\"code\": \"$CODE\"}")
VALID=$(echo "$RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin)['valid'])" 2>/dev/null)

if [ "$VALID" = "True" ]; then
    echo "✓ Code verified successfully: valid=$VALID"
else
    echo "✗ Code verification failed: valid=$VALID"
fi

# Test verify-2fa with invalid code
echo -e "\n6. Testing /verify-2fa endpoint (invalid code)..."
RESPONSE=$(curl -s -X POST http://localhost:8080/verify-2fa \
    -H "Content-Type: application/json" \
    -d '{"code": "000000"}')
VALID=$(echo "$RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin)['valid'])" 2>/dev/null)

if [ "$VALID" = "False" ]; then
    echo "✓ Invalid code correctly rejected: valid=$VALID"
else
    echo "✗ Invalid code was accepted (unexpected): valid=$VALID"
fi

echo -e "\n=== Testing Complete ==="
```

## Troubleshooting

### Container won't start
```bash
# Check logs
docker-compose logs

# Rebuild if needed
docker-compose build --no-cache
docker-compose up -d
```

### Endpoint returns 500 error
```bash
# Check container logs
docker-compose logs app

# Check if seed file exists
docker-compose exec app ls -la /data/seed.txt

# Check file permissions
docker-compose exec app ls -la /data /cron
```

### Can't connect to API
```bash
# Check if port 8080 is in use
netstat -an | findstr :8080  # Windows
lsof -i :8080                # Linux/Mac

# Check container status
docker-compose ps
```

## Quick Test Commands Summary

```bash
# 1. Health check
curl http://localhost:8080/health

# 2. Decrypt seed (replace with your encrypted seed)
curl -X POST http://localhost:8080/decrypt-seed \
  -H "Content-Type: application/json" \
  -d '{"encrypted_seed": "YOUR_BASE64_ENCRYPTED_SEED"}'

# 3. Generate 2FA code
curl http://localhost:8080/generate-2fa

# 4. Verify 2FA code (replace CODE with actual code)
curl -X POST http://localhost:8080/verify-2fa \
  -H "Content-Type: application/json" \
  -d '{"code": "123456"}'
```



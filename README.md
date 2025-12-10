# 2FA Microservice

A secure PKI-based Two-Factor Authentication (2FA) microservice built with FastAPI, implementing RSA encryption/decryption and TOTP-based authentication.

## Features

- **RSA 4096-bit key operations** with OAEP encryption and PSS signing
- **TOTP-based 2FA** with SHA-1, 30-second intervals, and 6-digit codes
- **REST API** with three endpoints for seed decryption, code generation, and verification
- **Cron job** that logs TOTP codes every minute
- **Docker containerization** with persistent volumes for data storage

## Tech Stack

- Python 3.11
- FastAPI
- Uvicorn
- cryptography (RSA operations)
- pyotp (TOTP generation/verification)
- Docker & Docker Compose

## Project Structure

```
.
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── config.py            # Configuration settings
│   ├── crypto_utils.py      # RSA operations
│   ├── totp_utils.py        # TOTP generation/verification
│   ├── seed_storage.py      # Seed file operations
│   ├── models.py            # Pydantic models
│   └── logging_config.py    # Logging setup
├── scripts/
│   ├── request_seed.py      # Request encrypted seed from instructor
│   ├── log_2fa_cron.py      # Cron script for logging TOTP codes
│   └── generate_commit_proof.py  # Generate commit proof
├── cron/
│   └── 2fa-cron             # Cron configuration
├── student_private.pem      # Student RSA private key (committed)
├── student_public.pem       # Student RSA public key (committed)
├── instructor_public.pem    # Instructor RSA public key (committed)
├── encrypted_seed.txt       # Encrypted seed (NOT committed, gitignored)
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Prerequisites

- Docker and Docker Compose installed
- Python 3.11+ (for local script execution)
- Git (for commit proof generation)

## Setup Instructions

### 1. Generate RSA Key Pairs

First, generate your RSA key pair (4096-bit, public exponent 65537):

```bash
# Generate private key
openssl genrsa -out student_private.pem 4096

# Extract public key
openssl rsa -in student_private.pem -pubout -out student_public.pem
```

**Note:** The assignment requires these keys to be committed to the repository.

### 2. Get Instructor Public Key

**IMPORTANT:** Obtain `instructor_public.pem` from your instructor and place it in the project root **before building the Docker image**. The Dockerfile requires this file to be present during the build process.

<img width="1375" height="938" alt="image" src="https://github.com/user-attachments/assets/1858bc6b-4979-4ffe-ba3e-36616b6759a0" />


### 3. Request Encrypted Seed

Before running the service, you need to request an encrypted seed from the instructor API:

1. Edit `scripts/request_seed.py` and update:
   - `STUDENT_ID`: Your student ID
   - `GITHUB_REPO_URL`: Your GitHub repository URL

2. Run the script:
```bash
python scripts/request_seed.py
```

This will create `encrypted_seed.txt` (which is gitignored and should not be committed).
<img width="1442" height="976" alt="image" src="https://github.com/user-attachments/assets/bb533448-fdfa-4529-a66e-90e9c3d7effc" />


### 4. Build and Run with Docker Compose

```bash
# Build the image
docker-compose build

# Start the service
docker-compose up -d

# View logs
docker-compose logs -f
```
<img width="1911" height="1016" alt="image" src="https://github.com/user-attachments/assets/bd1fcd03-b24a-4f6f-8fec-45dbd2eb59a5" />


The API will be available at `http://localhost:8080`.

## API Endpoints

### 1. POST `/decrypt-seed`

Decrypts the encrypted seed and saves it to `/data/seed.txt`.

**Request:**
```json
{
  "encrypted_seed": "BASE64_ENCODED_ENCRYPTED_SEED"
}
```

**Response:**
```json
{
  "status": "ok"
}
```

**Example:**
```bash
curl -X POST http://localhost:8080/decrypt-seed \
  -H "Content-Type: application/json" \
  -d '{"encrypted_seed": "YOUR_ENCRYPTED_SEED_BASE64"}'


```
<img width="1435" height="892" alt="image" src="https://github.com/user-attachments/assets/e95c9e5b-be16-4d0c-83c8-f0d0e9adb53f" />

### 2. GET `/generate-2fa`

Generates the current TOTP code and returns it with the remaining validity time.

**Response:**
```json
{
  "code": "123456",
  "valid_for": 17
}
```

**Example:**
```bash
curl http://localhost:8080/generate-2fa
```
<img width="1382" height="532" alt="image" src="https://github.com/user-attachments/assets/7e6b9263-1b9c-4474-a289-aeeab80f87b0" />


### 3. POST `/verify-2fa`

Verifies a TOTP code.

**Request:**
```json
{
  "code": "123456"
}
```

**Response:**
```json
{
  "valid": true
}
```

**Example:**
```bash
curl -X POST http://localhost:8080/verify-2fa \
  -H "Content-Type: application/json" \
  -d '{"code": "123456"}'
```
<img width="1395" height="617" alt="image" src="https://github.com/user-attachments/assets/a966f888-e5bf-41b3-82c7-f2c202ab7ead" />


### 4. GET `/health`

Health check endpoint.

**Response:**
```json
{
  "status": "healthy"
}
```
<img width="1383" height="481" alt="image" src="https://github.com/user-attachments/assets/9831ada0-840b-4391-84ad-8ce7d68a73f6" />


## Cron Job

The cron job runs every minute and logs the current TOTP code to `/cron/last_code.txt`.

To view the cron output:
```bash
docker exec <container_name> cat /cron/last_code.txt
```

Or using docker-compose:
```bash
docker-compose exec app cat /cron/last_code.txt
```

The output format is:
```
YYYY-MM-DD HH:MM:SS - 2FA Code: XXXXXX
```
<img width="1907" height="1022" alt="image" src="https://github.com/user-attachments/assets/8f418265-0ab1-4d2b-bf6b-2b2d0ecfd131" />


All timestamps are in UTC.

## Generate Commit Proof

To generate the commit proof for submission:

```bash
python scripts/generate_commit_proof.py
```

This script will:
1. Get the latest commit hash
2. Sign it with your private key (RSA-PSS-SHA256)
3. Encrypt the signature with the instructor's public key (RSA-OAEP-SHA256)
4. Output the base64-encoded encrypted signature

Copy the base64 string to your submission form.

<img width="1512" height="917" alt="image" src="https://github.com/user-attachments/assets/571d2bb4-6581-4a67-8a6b-d6f5631890df" />


## Testing Checklist

1. **Build and start container:**
   ```bash
   docker-compose build
   docker-compose up -d
   ```

2. **Decrypt seed:**
   ```bash
   curl -X POST http://localhost:8080/decrypt-seed \
     -H "Content-Type: application/json" \
     -d @- <<EOF
   {
     "encrypted_seed": "$(cat encrypted_seed.txt)"
   }
   EOF
   ```

3. **Generate 2FA code:**
   ```bash
   curl http://localhost:8080/generate-2fa
   ```

4. **Verify 2FA code:**
   ```bash
   # Get a valid code first
   CODE=$(curl -s http://localhost:8080/generate-2fa | jq -r '.code')
   
   # Verify it
   curl -X POST http://localhost:8080/verify-2fa \
     -H "Content-Type: application/json" \
     -d "{\"code\": \"$CODE\"}"
   ```

5. **Test error handling:**
   ```bash
   # Should return 500 if seed not decrypted
   # (after removing /data volume or restarting without decrypting)
   
   # Should return 400 if code missing
   curl -X POST http://localhost:8080/verify-2fa \
     -H "Content-Type: application/json" \
     -d '{}'
   ```

6. **Check cron output:**
   ```bash
   # Wait at least 70 seconds, then:
   docker-compose exec app cat /cron/last_code.txt
   ```

7. **Test persistence:**
   ```bash
   docker-compose restart
   # Seed should still be available
   curl http://localhost:8080/generate-2fa
   ```

## Cryptography Details

### RSA Operations

- **Key Size:** 4096 bits
- **Public Exponent:** 65537
- **Encryption/Decryption:** RSA-OAEP with SHA-256 (MGF1 with SHA-256)
- **Signing:** RSA-PSS with SHA-256, maximum salt length

### TOTP Configuration

- **Algorithm:** SHA-1
- **Time Step:** 30 seconds
- **Digits:** 6
- **Verification Window:** ±1 time step (±30 seconds)

### Seed Format

- **Length:** 64 characters
- **Format:** Hexadecimal (0-9, a-f)
- **Storage:** `/data/seed.txt` (persistent volume)

## Security Notes

- Private keys are never exposed via API endpoints
- Decrypted seeds are never logged or returned in API responses
- All operations use secure cryptographic primitives
- Timezone is set to UTC throughout the container

## Troubleshooting

### Container won't start
- Check Docker logs: `docker-compose logs`
- Ensure port 8080 is not already in use
- Verify all required files exist (keys, etc.)

### Cron not running
- Check cron logs: `docker-compose exec app cat /cron/last_code.txt`
- Verify cron service is running: `docker-compose exec app service cron status`
- Check file permissions on cron script

### API errors
- Ensure seed has been decrypted first (`POST /decrypt-seed`)
- Check that key files are present in the container
- Verify encrypted seed format is correct (base64)

## License

This project is part of an assignment and is provided as-is.


# Setup Checklist

Use this checklist to ensure everything is set up correctly before building and running the service.

## Pre-Build Checklist

- [ ] **RSA Key Pairs Generated**
  - `student_private.pem` exists (4096-bit, exponent 65537)
  - `student_public.pem` exists
  - Both keys are committed to the repository (assignment requirement)

- [ ] **Instructor Public Key**
  - `instructor_public.pem` obtained from instructor
  - Placed in project root directory
  - **CRITICAL:** Must exist before running `docker-compose build`

- [ ] **Update Script Variables**
  - Edit `scripts/request_seed.py`:
    - Set `STUDENT_ID` to your actual student ID
    - Set `GITHUB_REPO_URL` to your GitHub repository URL

- [ ] **Request Encrypted Seed**
  - Run: `python scripts/request_seed.py`
  - Verify `encrypted_seed.txt` was created
  - **DO NOT COMMIT** `encrypted_seed.txt` (it's gitignored)

## Build & Run Checklist

- [ ] **Build Docker Image**
  ```bash
  docker-compose build
  ```
  - Should complete without errors
  - All key files should be copied into image

- [ ] **Start Service**
  ```bash
  docker-compose up -d
  ```
  - Container should start successfully
  - Check logs: `docker-compose logs -f`

- [ ] **Verify API is Running**
  ```bash
  curl http://localhost:8080/health
  ```
  - Should return: `{"status":"healthy"}`

## Testing Checklist

- [ ] **Decrypt Seed**
  ```bash
  curl -X POST http://localhost:8080/decrypt-seed \
    -H "Content-Type: application/json" \
    -d "{\"encrypted_seed\": \"$(cat encrypted_seed.txt)\"}"
  ```
  - Should return: `{"status":"ok"}`

- [ ] **Generate 2FA Code**
  ```bash
  curl http://localhost:8080/generate-2fa
  ```
  - Should return: `{"code":"XXXXXX","valid_for":XX}`

- [ ] **Verify 2FA Code**
  ```bash
  # Get a code first
  CODE=$(curl -s http://localhost:8080/generate-2fa | python -c "import sys, json; print(json.load(sys.stdin)['code'])")
  
  # Verify it
  curl -X POST http://localhost:8080/verify-2fa \
    -H "Content-Type: application/json" \
    -d "{\"code\": \"$CODE\"}"
  ```
  - Should return: `{"valid":true}`

- [ ] **Test Error Handling**
  - Call `/generate-2fa` before `/decrypt-seed` → Should return 500 error
  - Call `/verify-2fa` with empty body → Should return 400 error

- [ ] **Verify Cron Job**
  - Wait at least 70 seconds after container start
  - Check: `docker-compose exec app cat /cron/last_code.txt`
  - Should see lines like: `YYYY-MM-DD HH:MM:SS - 2FA Code: XXXXXX`
  - Timestamps should be in UTC

- [ ] **Test Persistence**
  - Restart container: `docker-compose restart`
  - Call `/generate-2fa` → Should still work (seed persisted in volume)

## Submission Checklist

- [ ] **Generate Commit Proof**
  ```bash
  python scripts/generate_commit_proof.py
  ```
  - Copy the base64 encrypted signature
  - Submit with your assignment

- [ ] **Verify Repository**
  - All required files are committed
  - `encrypted_seed.txt` is NOT committed (check `.gitignore`)
  - Key files (`student_*.pem`) ARE committed
  - Cron file has LF line endings (check `.gitattributes`)

## Troubleshooting

### Container won't start
- Check: `docker-compose logs`
- Verify: All key files exist before build
- Verify: Port 8080 is not in use

### Cron not running
- Check: `docker-compose exec app service cron status`
- Check: `docker-compose exec app cat /cron/last_code.txt`
- Verify: Cron file permissions: `docker-compose exec app ls -la /etc/cron.d/2fa-cron`

### API errors
- Verify seed was decrypted: `docker-compose exec app ls -la /data/seed.txt`
- Check API logs: `docker-compose logs app`

### Permission errors
- Verify volumes are writable: `docker-compose exec app ls -la /data /cron`
- Check file ownership: Should be `appuser:appuser`



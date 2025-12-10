# Postman Testing Guide

This guide shows you how to test all 3 endpoints using Postman.

## Quick Setup

### Step 1: Import the Collection

1. Open Postman
2. Click **Import** button (top left)
3. Select the file: `2FA_Microservice.postman_collection.json`
4. The collection will appear in your Postman workspace

### Step 2: Start the Docker Container

Make sure your service is running:

```powershell
docker-compose up -d
```

Verify it's running:
```powershell
docker-compose ps
```

## Testing the Endpoints

### 1. Health Check (Optional)

**Request:** `GET http://localhost:8080/health`

- Click on **"Health Check"** in the collection
- Click **Send**
- **Expected Response:**
  ```json
  {
    "status": "healthy"
  }
  ```

---

### 2. Decrypt Seed (REQUIRED FIRST STEP)

**Request:** `POST http://localhost:8080/decrypt-seed`

**Before testing:**
1. Make sure you have `encrypted_seed.txt` file
2. If you don't have it, run: `python scripts/request_seed.py`

**Steps:**
1. Click on **"Decrypt Seed"** in the collection
2. In the **Body** tab, you'll see:
   ```json
   {
       "encrypted_seed": "PASTE_YOUR_ENCRYPTED_SEED_HERE"
   }
   ```
3. Open `encrypted_seed.txt` in a text editor
4. Copy the entire content (it's a long base64 string)
5. Replace `PASTE_YOUR_ENCRYPTED_SEED_HERE` with the copied content
6. Click **Send**

**Expected Response (Success):**
```json
{
    "status": "ok"
}
```

**Expected Response (Error):**
```json
{
    "detail": "Decryption failed"
}
```

**Common Issues:**
- If you get a 500 error, check:
  - The encrypted seed is correct (no extra spaces/newlines)
  - The private key file exists in the container
  - Check container logs: `docker-compose logs app`

---

### 3. Generate 2FA Code

**Request:** `GET http://localhost:8080/generate-2fa`

**Steps:**
1. Click on **"Generate 2FA Code"** in the collection
2. Click **Send** (no body needed for GET request)

**Expected Response:**
```json
{
    "code": "123456",
    "valid_for": 17
}
```

- `code`: 6-digit TOTP code (changes every 30 seconds)
- `valid_for`: Seconds remaining in current 30-second window

**Note:** The test script automatically saves the code to an environment variable `last_2fa_code` for use in the next request.

**Common Issues:**
- If you get a 500 error with "Seed not decrypted yet":
  - Make sure you ran **"Decrypt Seed"** first
  - Check: `docker-compose exec app ls -la /data/seed.txt`

---

### 4. Verify 2FA Code

You have 3 options in the collection:

#### Option A: Verify with Auto-Saved Code (Recommended)

**Request:** `POST http://localhost:8080/verify-2fa`

1. Click on **"Verify 2FA Code (Valid)"**
2. The body automatically uses `{{last_2fa_code}}` from the previous request
3. Click **Send**

**Expected Response (Valid Code):**
```json
{
    "valid": true
}
```

#### Option B: Verify with Invalid Code

**Request:** `POST http://localhost:8080/verify-2fa`

1. Click on **"Verify 2FA Code (Invalid)"**
2. It uses code `"000000"` (always invalid)
3. Click **Send**

**Expected Response (Invalid Code):**
```json
{
    "valid": false
}
```

#### Option C: Verify with Manual Code

**Request:** `POST http://localhost:8080/verify-2fa`

1. Click on **"Verify 2FA Code (Manual)"**
2. Replace `"123456"` in the body with any code you want to test
3. Click **Send**

---

## Complete Testing Workflow

Follow this order:

1. ✅ **Health Check** → Verify API is running
2. ✅ **Decrypt Seed** → Decrypt and save the seed (REQUIRED)
3. ✅ **Generate 2FA Code** → Get current TOTP code
4. ✅ **Verify 2FA Code (Valid)** → Verify the code from step 3
5. ✅ **Verify 2FA Code (Invalid)** → Test error handling

---

## Postman Environment Variables (Optional)

You can create a Postman environment for easier testing:

1. Click **Environments** (left sidebar)
2. Click **+** to create new environment
3. Add variables:
   - `base_url` = `http://localhost:8080`
   - `encrypted_seed` = (paste your encrypted seed here)
4. Save the environment
5. Select the environment from the dropdown (top right)

Then you can use `{{base_url}}` and `{{encrypted_seed}}` in your requests.

---

## Troubleshooting in Postman

### Connection Refused
- **Error:** "Could not get any response"
- **Solution:** 
  - Check if container is running: `docker-compose ps`
  - Start container: `docker-compose up -d`
  - Verify port 8080 is not blocked

### 500 Internal Server Error
- **Error:** "Decryption failed" or "Seed not decrypted yet"
- **Solution:**
  - Check container logs: `docker-compose logs app`
  - Verify encrypted seed is correct (no extra characters)
  - Make sure you ran "Decrypt Seed" before "Generate 2FA"

### 400 Bad Request
- **Error:** "Missing code"
- **Solution:**
  - Check the request body has `"code"` field
  - Ensure JSON is valid (no trailing commas)

### Code Verification Always Returns False
- **Issue:** Valid codes are rejected
- **Solution:**
  - TOTP codes change every 30 seconds
  - Generate a fresh code and verify immediately
  - Codes are only valid for ±30 seconds (1 time step window)

---

## Example Request Bodies

### Decrypt Seed
```json
{
    "encrypted_seed": "aVeryLongBase64EncodedStringHere..."
}
```

### Verify 2FA
```json
{
    "code": "123456"
}
```

---

## Postman Collection Features

The collection includes:
- ✅ Pre-configured requests for all endpoints
- ✅ Automatic test scripts (check the "Tests" tab)
- ✅ Environment variable support
- ✅ Request descriptions and examples

---

## Quick Reference

| Endpoint | Method | Body Required | Description |
|----------|--------|---------------|-------------|
| `/health` | GET | No | Health check |
| `/decrypt-seed` | POST | Yes | Decrypt and save seed |
| `/generate-2fa` | GET | No | Generate TOTP code |
| `/verify-2fa` | POST | Yes | Verify TOTP code |

---

## Tips

1. **Use the Collection Runner:**
   - Click on the collection name
   - Click **Run**
   - Select requests to run in sequence
   - Great for automated testing!

2. **Save Responses:**
   - Click **Save Response** after each request
   - Useful for debugging

3. **View Test Results:**
   - After sending a request, check the **Test Results** tab
   - The collection includes automatic tests

4. **Use Variables:**
   - Create environment variables for base URL
   - Makes it easy to switch between dev/prod

---

## Need Help?

If you encounter issues:
1. Check container logs: `docker-compose logs app`
2. Verify container is running: `docker-compose ps`
3. Test with curl first to isolate Postman issues
4. Check the `TEST_ENDPOINTS.md` file for curl examples



from fastapi import FastAPI, HTTPException
from crypto_utils import decrypt_seed, load_private_key
from storage import save_seed, load_seed
from totp_utils import generate_totp, verify_totp

app = FastAPI()

@app.get("/")
def health_check():
    return {"status": "ok", "service": "pki-2fa-microservice"}

PRIVATE_KEY_PATH = "/keys/student_private.pem"

@app.post("/decrypt-seed")
def decrypt_seed_api(payload: dict):
    encrypted_seed = payload.get("encrypted_seed")
    if not encrypted_seed:
        raise HTTPException(status_code=400, detail="Missing encrypted_seed")

    try:
        private_key = load_private_key(PRIVATE_KEY_PATH)
        seed = decrypt_seed(encrypted_seed, private_key)
        save_seed(seed)
        return {"status": "seed stored"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Decryption failed: {str(e)}")

@app.get("/generate-2fa")
def generate_2fa():
    seed = load_seed()
    if not seed:
        raise HTTPException(status_code=400, detail="Seed not initialized")
    return {"code": generate_totp(seed)}

@app.post("/verify-2fa")
def verify_2fa(payload: dict):
    code = payload.get("code")
    seed = load_seed()
    if not seed:
        raise HTTPException(status_code=400, detail="Seed not initialized")
    return {"valid": verify_totp(seed, code)}

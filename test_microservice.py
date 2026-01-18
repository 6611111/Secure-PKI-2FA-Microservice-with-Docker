import requests
import time
import base64
import os
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding
import pyotp

BASE_URL = "http://localhost:8080"
PUBLIC_KEY_PATH = "keys/student_public.pem"

def encrypt_seed(seed, public_key_path):
    with open(public_key_path, "rb") as f:
        public_key = serialization.load_pem_public_key(f.read())
    
    encrypted = public_key.encrypt(
        seed.encode(),
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )
    return base64.b64encode(encrypted).decode()

def test_decrypt_seed():
    print(f"Testing POST {BASE_URL}/decrypt-seed...")
    seed = pyotp.random_base32()
    encrypted_seed = encrypt_seed(seed, PUBLIC_KEY_PATH)
    
    try:
        response = requests.post(f"{BASE_URL}/decrypt-seed", json={"encrypted_seed": encrypted_seed})
        if response.status_code == 200:
            print("PASS: Seed decrypted and stored.")
            return seed
        else:
            print(f"FAIL: Status {response.status_code}, {response.text}")
            return None
    except Exception as e:
        print(f"FAIL: Connection error: {e}")
        return None

def test_generate_2fa(expected_seed):
    print(f"Testing GET {BASE_URL}/generate-2fa...")
    try:
        response = requests.get(f"{BASE_URL}/generate-2fa")
        if response.status_code == 200:
            data = response.json()
            code = data.get("code")
            totp = pyotp.TOTP(expected_seed)
            if totp.verify(code):
                 print(f"PASS: Generated code {code} is valid.")
                 return code
            else:
                 print(f"FAIL: Code {code} is invalid. Expected something else.")
        else:
            print(f"FAIL: Status {response.status_code}, {response.text}")
    except Exception as e:
        print(f"FAIL: Connection error: {e}")

def test_verify_2fa(valid_code):
    print(f"Testing POST {BASE_URL}/verify-2fa...")
    try:
        # Test valid code
        response = requests.post(f"{BASE_URL}/verify-2fa", json={"code": valid_code})
        if response.status_code == 200 and response.json().get("valid") is True:
            print("PASS: Valid code verified.")
        else:
             print(f"FAIL: Valid code verification failed. {response.text}")

        # Test invalid code
        response = requests.post(f"{BASE_URL}/verify-2fa", json={"code": "000000"})
        if response.status_code == 200 and response.json().get("valid") is False:
             print("PASS: Invalid code rejected.")
        else:
             print(f"FAIL: Invalid code verification failed. {response.text}")

    except Exception as e:
        print(f"FAIL: Connection error: {e}")

if __name__ == "__main__":
    if not os.path.exists(PUBLIC_KEY_PATH):
        print(f"Error: {PUBLIC_KEY_PATH} not found. Ensure keys are generated.")
        exit(1)

    print("--- Starting Microservice Verification ---")
    seed = test_decrypt_seed()
    if seed:
        time.sleep(1) # Give it a moment (not strictly necessary but safe)
        code = test_generate_2fa(seed)
        if code:
            test_verify_2fa(code)
    print("--- Verification Complete ---")

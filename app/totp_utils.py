import pyotp

def generate_totp(seed):
    totp = pyotp.TOTP(seed)
    return totp.now()

def verify_totp(seed, code):
    totp = pyotp.TOTP(seed)
    return totp.verify(code)

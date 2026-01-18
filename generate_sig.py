from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding
import base64

def generate_signature(commit_hash, student_private_path, instructor_public_path):
    # Load keys
    with open(student_private_path, "rb") as f:
        student_private_key = serialization.load_pem_private_key(f.read(), password=None)
    
    with open(instructor_public_path, "rb") as f:
        instructor_public_key = serialization.load_pem_public_key(f.read())

    # Sign the commit hash with student's private key
    # Using PSS padding with SHA256 as it's modern and secure
    signature = student_private_key.sign(
        commit_hash.encode(),
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )

    # Encrypt the signature with instructor's public key using RSA OAEP
    encrypted_signature = instructor_public_key.encrypt(
        signature,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )

    # Base64 encode the result
    return base64.b64encode(encrypted_signature).decode()

if __name__ == "__main__":
    COMMIT_HASH = "10908eee30aadc80d3685653f38cbc2a350066b6"
    STUDENT_PRIVATE = "keys/student_private.pem"
    INSTRUCTOR_PUBLIC = "keys/instructor_public.pem"
    
    sig = generate_signature(COMMIT_HASH, STUDENT_PRIVATE, INSTRUCTOR_PUBLIC)
    print(sig)
    with open("commit_signature.txt", "w") as f:
        f.write(sig)

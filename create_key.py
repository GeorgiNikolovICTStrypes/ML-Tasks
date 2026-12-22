import secrets
import string

def generate_secret_key(length=50):
    # Define the characters allowed in the secret key
    characters = string.ascii_letters + string.digits + string.punctuation
    # Use secrets.choice for cryptographic security
    return ''.join(secrets.choice(characters) for _ in range(length))

print(generate_secret_key())
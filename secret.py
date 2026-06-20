import secrets

# Generates a 32-byte (256-bit) secret key as a hex string
secret_key_hex = secrets.token_hex(32)
print(f"Hex Secret: {secret_key_hex}")

# Generates a URL-safe Base64 encoded secret key
secret_key_url = secrets.token_urlsafe(32)
print(f"URL-Safe Secret: {secret_key_url}")

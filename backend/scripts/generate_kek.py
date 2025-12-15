"""Generate a Key Encryption Key (KEK) for API key encryption."""
from cryptography.fernet import Fernet

def generate_kek():
    """Generate and display a new KEK."""
    kek = Fernet.generate_key()
    print("=" * 60)
    print("KEY ENCRYPTION KEY (KEK) - Save this securely!")
    print("=" * 60)
    print(kek.decode())
    print("=" * 60)
    print("\nAdd this to your .env file:")
    print(f"KEY_ENCRYPTION_KEY={kek.decode()}")
    print("\n⚠️  WARNING: Keep this key secure! Store it in a secret manager in production.")
    print("=" * 60)

if __name__ == "__main__":
    generate_kek()


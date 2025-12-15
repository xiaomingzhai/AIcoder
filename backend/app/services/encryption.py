"""Encryption service for API keys."""
from cryptography.fernet import Fernet
from app.config import settings
import os
import logging

logger = logging.getLogger(__name__)


class EncryptionService:
    """Service for encrypting and decrypting API keys."""
    
    def __init__(self):
        """Initialize encryption service with KEK from secret manager."""
        # In production, retrieve KEK from AWS KMS / GCP Secrets Manager / HashiCorp Vault
        # For now, use environment variable (should be moved to secret manager)
        kek = settings.KEY_ENCRYPTION_KEY or os.getenv("KEY_ENCRYPTION_KEY")
        if not kek:
            logger.warning("KEY_ENCRYPTION_KEY not set. Encryption will fail.")
            self.cipher = None
        else:
            try:
                self.cipher = Fernet(kek.encode())
            except Exception as e:
                logger.error(f"Failed to initialize encryption: {e}")
                self.cipher = None
    
    def encrypt_api_key(self, raw_key: str) -> str:
        """Encrypt API key before storage."""
        if not self.cipher:
            raise ValueError("Encryption service not properly initialized")
        return self.cipher.encrypt(raw_key.encode()).decode()
    
    def decrypt_api_key(self, encrypted_key: str) -> str:
        """Decrypt API key just-in-time in memory.
        
        WARNING: This should only be called in worker processes,
        and the decrypted key should be discarded immediately after use.
        """
        if not self.cipher:
            raise ValueError("Encryption service not properly initialized")
        return self.cipher.decrypt(encrypted_key.encode()).decode()
    
    @staticmethod
    def generate_kek() -> str:
        """Generate a new Key Encryption Key (for initial setup)."""
        return Fernet.generate_key().decode()


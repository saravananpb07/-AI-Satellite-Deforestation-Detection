"""AES-256-GCM encryption/decryption for evidence packages."""

import base64
import json
import os
from typing import Tuple

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from app.config.settings import get_settings

settings = get_settings()

NONCE_SIZE = 12  # 96-bit nonce for GCM


def _get_aes_key() -> bytes:
    """Load AES-256 key from settings. Key must be 32-byte hex-encoded."""
    key_hex = settings.aes_key
    if not key_hex:
        # Generate a deterministic dev key from SECRET_KEY (NOT for production)
        import hashlib
        key_hex = hashlib.sha256(settings.secret_key.encode()).hexdigest()
    key_bytes = bytes.fromhex(key_hex)
    if len(key_bytes) != 32:
        raise ValueError("AES key must be 32 bytes (256 bits).")
    return key_bytes


def encrypt_evidence(evidence_data: dict) -> Tuple[str, str]:
    """
    Encrypt an evidence package using AES-256-GCM.

    Returns:
        (encrypted_b64, key_id) - Base64-encoded ciphertext and a key reference ID.
        The actual key is NEVER returned.
    """
    key = _get_aes_key()
    aesgcm = AESGCM(key)
    nonce = os.urandom(NONCE_SIZE)

    plaintext = json.dumps(evidence_data, default=str).encode("utf-8")
    ciphertext = aesgcm.encrypt(nonce, plaintext, None)

    # Prepend nonce to ciphertext for storage
    encrypted_payload = nonce + ciphertext
    encrypted_b64 = base64.b64encode(encrypted_payload).decode("utf-8")

    # Key ID is a safe reference — never the actual key
    import hashlib
    key_id = f"KEY-{hashlib.sha256(key[:8]).hexdigest()[:16].upper()}"

    return encrypted_b64, key_id


def decrypt_evidence(encrypted_b64: str) -> dict:
    """
    Decrypt an AES-256-GCM encrypted evidence package.

    Args:
        encrypted_b64: Base64-encoded (nonce + ciphertext)

    Returns:
        Original evidence dict.
    """
    key = _get_aes_key()
    aesgcm = AESGCM(key)

    encrypted_payload = base64.b64decode(encrypted_b64)
    nonce = encrypted_payload[:NONCE_SIZE]
    ciphertext = encrypted_payload[NONCE_SIZE:]

    plaintext = aesgcm.decrypt(nonce, ciphertext, None)
    return json.loads(plaintext.decode("utf-8"))

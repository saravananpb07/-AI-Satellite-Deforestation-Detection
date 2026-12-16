"""RSA-4096 digital signature generation and verification."""

import base64
import hashlib
from datetime import datetime, timezone
from pathlib import Path
from typing import Tuple

from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.exceptions import InvalidSignature

from app.config.settings import get_settings

settings = get_settings()


def _ensure_keys_exist() -> None:
    """Generate RSA-4096 key pair if not present (dev/prototype only)."""
    priv_path = Path(settings.signing_private_key_path)
    pub_path = Path(settings.signing_public_key_path)

    if not priv_path.parent.exists():
        priv_path.parent.mkdir(parents=True, exist_ok=True)

    if not priv_path.exists() or not pub_path.exists():
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=4096,
            backend=default_backend(),
        )
        priv_path.write_bytes(
            private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.TraditionalOpenSSL,
                encryption_algorithm=serialization.NoEncryption(),
            )
        )
        pub_path.write_bytes(
            private_key.public_key().public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo,
            )
        )


def _load_private_key():
    _ensure_keys_exist()
    priv_bytes = Path(settings.signing_private_key_path).read_bytes()
    return serialization.load_pem_private_key(priv_bytes, password=None, backend=default_backend())


def _load_public_key():
    _ensure_keys_exist()
    pub_bytes = Path(settings.signing_public_key_path).read_bytes()
    return serialization.load_pem_public_key(pub_bytes, backend=default_backend())


def sign_evidence(evidence_hash: str) -> Tuple[str, str]:
    """
    Sign the evidence hash with the private RSA-4096 key.

    Args:
        evidence_hash: SHA-256 hex digest of the evidence package.

    Returns:
        (signature_b64, algorithm) - Base64-encoded signature string.
        The private key is NEVER returned.
    """
    private_key = _load_private_key()
    message = evidence_hash.encode("utf-8")
    signature = private_key.sign(message, padding.PKCS1v15(), hashes.SHA256())
    signature_b64 = base64.b64encode(signature).decode("utf-8")
    return signature_b64, "RSA-4096"


def verify_signature(evidence_hash: str, signature_b64: str) -> bool:
    """
    Verify an RSA-4096 signature using the public key.

    Returns:
        True if the signature is valid.
    """
    try:
        public_key = _load_public_key()
        signature = base64.b64decode(signature_b64)
        message = evidence_hash.encode("utf-8")
        public_key.verify(signature, message, padding.PKCS1v15(), hashes.SHA256())
        return True
    except InvalidSignature:
        return False
    except Exception:
        return False

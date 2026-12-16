"""Cryptographic hashing for evidence integrity verification."""

import hashlib
import json
from typing import Any, Dict


def hash_evidence(evidence_data: Dict[str, Any]) -> str:
    """
    Generate a SHA-256 hash of evidence data.
    The hash is stable for the same evidence content.

    Returns:
        Hex-encoded SHA-256 digest.
    """
    # Canonical JSON serialisation for deterministic hashing
    canonical = json.dumps(evidence_data, sort_keys=True, default=str)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def verify_evidence_integrity(evidence_data: Dict[str, Any], stored_hash: str) -> bool:
    """
    Verify that evidence has not been tampered with.

    Returns:
        True if the computed hash matches the stored hash.
    """
    computed = hash_evidence(evidence_data)
    return computed == stored_hash

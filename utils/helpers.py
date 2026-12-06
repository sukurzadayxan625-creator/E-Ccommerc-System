from datetime import datetime, timezone
from hashlib import pbkdf2_hmac
import hmac
import secrets
import uuid

tokenHex = secrets.token_hex
compareDigest = hmac.compare_digest


def newId():
    return str(uuid.uuid4())


def nowUtc():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def hashPassword(password, salt=None):
    salt = salt or tokenHex(16)
    passwordBytes = password.encode("utf-8")
    saltBytes = bytes.fromhex(salt)
    digest = pbkdf2_hmac(
        "sha256",
        passwordBytes,
        saltBytes,
        200000,
    )
    return f"pbkdf2Sha256${salt}${digest.hex()}"


def verifyPassword(password, storedHash):
    try:
        algorithm, salt, expectedHash = storedHash.split("$", 2)
        if algorithm != "pbkdf2Sha256":
            return False

        actualHash = hashPassword(password, salt).split("$", 2)[2]
        return compareDigest(actualHash, expectedHash)
    except (AttributeError, ValueError):
        return False


def money(value):
    return f"{float(value):.2f} AZN"
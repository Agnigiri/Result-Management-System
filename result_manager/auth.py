"""Password hashing and field checks for staff accounts."""

from __future__ import annotations

import hashlib
import hmac
import os
import re

_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_USERNAME = re.compile(r"^[A-Za-z0-9_]{3,30}$")
_ITERATIONS = 210_000


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, _ITERATIONS
    )
    return f"{_ITERATIONS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        iterations, salt_hex, digest_hex = stored.split("$", 2)
        digest = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(salt_hex),
            int(iterations),
        )
    except (ValueError, TypeError):
        return False
    return hmac.compare_digest(digest.hex(), digest_hex)


def validate_signup(
    name: str,
    username: str,
    email: str,
    password: str,
    confirm: str,
) -> str | None:
    name = name.strip()
    username = username.strip()
    email = email.strip()
    if not name or not username or not email or not password or not confirm:
        return "Fill in every field."
    if len(name) > 80:
        return "Keep the name under 80 characters."
    if not _USERNAME.match(username):
        return "Usernames use 3–30 letters, numbers, or underscores."
    if not _EMAIL.match(email) or len(email) > 80:
        return "Enter a valid email address."
    if len(password) < 6:
        return "Use a password of at least 6 characters."
    if password != confirm:
        return "Password and confirmation do not match."
    return None

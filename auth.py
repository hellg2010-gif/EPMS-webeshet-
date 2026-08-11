"""
AURION EPMS – Authentication & Authorization module
Clear separation of concerns: hashing, verification, lockout, roles.
Stdlib only (salted SHA-256). For production with dependencies, swap to bcrypt/argon2.
"""

from __future__ import annotations
import hashlib
import secrets
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
from models.database import Database
from models.data_models import generate_id

# ---------- Config ----------
MAX_FAILED_ATTEMPTS = 5
LOCKOUT_MINUTES = 15
MIN_PASSWORD_LENGTH = 6
VALID_ROLES = ("worker", "supervisor", "admin", "executive")


# ---------- Password hashing ----------
def generate_salt() -> str:
    return secrets.token_hex(16)


def hash_password(password: str, salt: str) -> str:
    """Salted SHA-256. Replace with bcrypt/argon2 when external deps are allowed."""
    return hashlib.sha256((salt + password).encode("utf-8")).hexdigest()


def verify_password(password: str, salt: str, stored_hash: str) -> bool:
    if not salt or not stored_hash:
        return False
    return hash_password(password, salt) == stored_hash


# ---------- User lifecycle ----------
def create_user(
    db: Database,
    username: str,
    password: str,
    role: str,
    name: str = "",
    employee_id: Optional[str] = None,
) -> Dict[str, Any]:
    username = username.strip().lower()
    role = role.strip().lower()

    if not username:
        raise ValueError("Username required")
    if len(password) < MIN_PASSWORD_LENGTH:
        raise ValueError(f"Password must be at least {MIN_PASSWORD_LENGTH} characters")
    if role not in VALID_ROLES:
        raise ValueError(f"Role must be one of: {', '.join(VALID_ROLES)}")
    if db.get_user_by_username(username):
        raise ValueError("Username already exists")

    salt = generate_salt()
    user = {
        "id": generate_id("user_"),
        "username": username,
        "password_hash": hash_password(password, salt),
        "salt": salt,
        "role": role,
        "name": name or username,
        "employee_id": employee_id,
        "is_active": True,
        "failed_attempts": 0,
        "locked_until": None,
        "created_at": datetime.utcnow().isoformat(),
    }
    db.save_user(user)
    return user


def seed_default_users(db: Database) -> None:
    """Idempotent seed of demo accounts."""
    if db.get_all_users():
        return
    defaults = [
        ("admin", "aurion2026", "admin", "System Admin", None),
        ("worker", "worker123", "worker", "Demo Worker", "emp_002"),
        ("supervisor", "super123", "supervisor", "Amina Hassan", "emp_001"),
        ("ceo", "ceo2026", "executive", "CEO / Senior Leadership", None),
    ]
    for username, password, role, name, emp_id in defaults:
        create_user(db, username, password, role, name, emp_id)
    print("  Default users created (salted hashes): admin / worker / supervisor / ceo")
    print("  (Change passwords immediately in production)")


# ---------- Login ----------
def attempt_login(db: Database, username: str, password: str) -> Dict[str, Any]:
    """
    Returns a session dict on success.
    Raises ValueError with a safe message on failure (no user enumeration beyond lockout).
    """
    username = username.strip().lower()
    user = db.get_user_by_username(username)

    if not user:
        raise ValueError("Invalid credentials")

    # Lockout check
    if user.get("locked_until"):
        try:
            locked = datetime.fromisoformat(user["locked_until"])
            if datetime.utcnow() < locked:
                remaining = int((locked - datetime.utcnow()).total_seconds() / 60) + 1
                raise ValueError(f"Account locked. Try again in ~{remaining} minutes.")
            # Lock expired – clear
            db.update_login_attempts(username, 0, None)
            user["failed_attempts"] = 0
        except ValueError:
            raise
        except Exception:
            pass

    if not user.get("is_active", True):
        raise ValueError("Account is disabled. Contact admin.")

    salt = user.get("salt") or ""
    if not verify_password(password, salt, user["password_hash"]):
        fails = (user.get("failed_attempts") or 0) + 1
        locked_until = None
        if fails >= MAX_FAILED_ATTEMPTS:
            locked_until = (datetime.utcnow() + timedelta(minutes=LOCKOUT_MINUTES)).isoformat()
            db.update_login_attempts(username, fails, locked_until)
            raise ValueError(f"Too many failures. Account locked for {LOCKOUT_MINUTES} minutes.")
        db.update_login_attempts(username, fails, None)
        remaining = MAX_FAILED_ATTEMPTS - fails
        raise ValueError(f"Invalid credentials. ({remaining} attempts left)")

    # Success
    db.update_login_attempts(username, 0, None)
    return {
        "id": user.get("employee_id") or user["id"],
        "name": user["name"],
        "role": user["role"],
        "username": user["username"],
    }


def require_role(session: Dict[str, Any], allowed: List[str]) -> None:
    if session.get("role") not in allowed:
        raise PermissionError(f"Role '{session.get('role')}' not permitted. Need one of: {allowed}")

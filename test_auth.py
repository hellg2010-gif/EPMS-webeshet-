"""Tests for hardened auth and user management."""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.database import Database
from models.data_models import generate_id
import hashlib
from datetime import datetime


def hash_password(password: str, salt: str = "") -> str:
    return hashlib.sha256((salt + password).encode("utf-8")).hexdigest()


def test_user_crud():
    db = Database(db_path="/tmp/test_auth_v13.db")
    uid = generate_id("u_")
    salt = "testsalt12345678abcdef"
    db.save_user({
        "id": uid,
        "username": "testuser",
        "password_hash": hash_password("secret", salt),
        "salt": salt,
        "role": "worker",
        "name": "Test User",
        "is_active": True,
        "failed_attempts": 0,
        "created_at": datetime.utcnow().isoformat()
    })
    user = db.get_user_by_username("testuser")
    assert user is not None
    assert user["role"] == "worker"
    assert user.get("salt") == salt
    assert user["password_hash"] == hash_password("secret", salt)
    print("✅ Auth CRUD test passed")


if __name__ == "__main__":
    test_user_crud()

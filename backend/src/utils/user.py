from bcrypt import gensalt, hashpw
from typing import Any
import jwt
import os
from dotenv import load_dotenv
from datetime import datetime, timezone, timedelta
import secrets
import string

load_dotenv()

# Hacks to not trigger pylance check
_JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = "SHA256"
if _JWT_SECRET_KEY is None:
    raise KeyError("Environment variable not found.")
JWT_SECRET_KEY: str = _JWT_SECRET_KEY


def hash_password(password: str) -> tuple[str, str]:
    password_bytes = password.encode("utf-8")
    salt = gensalt()
    hashed = hashpw(password_bytes, salt)
    return hashed.decode("utf-8"), salt.decode("utf-8")


def verify_password(password: str, salt: str, hashed: str) -> bool:
    password_bytes = password.encode("utf-8")
    salt_bytes = salt.encode("utf-8")
    hashed_bytes = hashed.encode("utf-8")
    re_hashed = hashpw(password_bytes, salt_bytes)
    return re_hashed == hashed_bytes


def create_jwt_access_token(user_id: str):
    expiry_time = datetime.now(timezone.utc) + timedelta(days=7)
    encode_data: dict[str, Any] = {"exp": expiry_time, "user_id": user_id}

    return jwt.encode(encode_data, JWT_SECRET_KEY, ALGORITHM)


def create_refresh_token() -> str:
    alphabet = string.ascii_letters + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(16))


def decode_jwt_token(token: str) -> str:
    data = jwt.decode(token, JWT_SECRET_KEY, ALGORITHM)
    if "user_id" in data:
        raise ValueError("Can not decode authentication token")

    return data["user_id"]

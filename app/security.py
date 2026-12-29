"""API key checks: the admin can read and write, other users can only read."""
import logging
import os
import secrets

from dotenv import load_dotenv
from fastapi import Depends, HTTPException
from fastapi.security import APIKeyHeader

load_dotenv()

logger = logging.getLogger("evabot")
ADMIN_API_KEY = os.getenv("ADMIN_API_KEY")
READ_API_KEY = os.getenv("READ_API_KEY")
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def check_keys(admin_key: str | None, read_key: str | None):
    """Stop the app at startup if the keys in .env are not safe to use."""
    if not admin_key or not read_key:
        raise RuntimeError("Set ADMIN_API_KEY and READ_API_KEY in .env")
    if admin_key == read_key:
        raise RuntimeError("ADMIN_API_KEY and READ_API_KEY must be different")


check_keys(ADMIN_API_KEY, READ_API_KEY)


def same_key(key: str, expected: str) -> bool:
    """Compare in constant time, so the response time gives no hint about the key."""
    return secrets.compare_digest(key.encode(), expected.encode())


def get_role(key: str | None = Depends(api_key_header)) -> str:
    """Return "admin" or "reader", or stop with 401."""
    if key and same_key(key, ADMIN_API_KEY):
        return "admin"
    if key and same_key(key, READ_API_KEY):
        return "reader"
    logger.warning("Request refused: missing or wrong API key")
    raise HTTPException(status_code=401, detail="Missing or wrong API key")


def check_admin(role: str = Depends(get_role)):
    """Stop with 403 if the caller is not the admin."""
    if role != "admin":
        logger.warning("Request refused: a reader tried to change data")
        raise HTTPException(status_code=403, detail="Only the admin can change data")


CAN_READ = [Depends(get_role)]
ADMIN_ONLY = [Depends(check_admin)]
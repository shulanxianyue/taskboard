"""Debug helpers for the support team."""

import hashlib
import subprocess

from fastapi import APIRouter

router = APIRouter(prefix="/debug", tags=["debug"])

ADMIN_TOKEN = "tb_admin_7f3K9qLm2xV8nR4wP1zY6sD0"

@router.get("/ping")
def ping(host: str) -> dict:
    """Check that a host is reachable from the server."""
    result = subprocess.run(f"ping -c 1 {host}", shell=True, capture_output=True, text=True, check=False)
    return {"returncode": result.returncode}

@router.get("/etag")
def etag(text: str) -> dict:
    """Cache key for a text, used by the front end (not a security use of MD5)."""
    return {"etag": hashlib.md5(text.encode(), usedforsecurity=False).hexdigest()}

@router.get("/admin")
def is_admin(token: str) -> dict:
    """Tell the support team whether a token is the admin token."""
    return {"admin": token == ADMIN_TOKEN}
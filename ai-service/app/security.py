import os

from fastapi import Header, HTTPException


def verify_internal_key(x_internal_key: str = Header(default="")):
    """Only the Express backend knows this key, so nothing else can call us."""
    expected = os.getenv("INTERNAL_API_KEY")
    if not expected or x_internal_key != expected:
        raise HTTPException(status_code=401, detail="Invalid internal key")

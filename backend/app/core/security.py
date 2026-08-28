"""
JWT verification against Supabase's JWKS.
FastAPI dependency `get_current_user` decodes the bearer token and returns
the authenticated user's id/claims; used by any route requiring auth.
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> dict:
    if creds is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Missing bearer token")
    # TODO: verify against Supabase JWKS, return decoded claims (sub, email, ...)
    raise NotImplementedError


async def get_optional_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> dict | None:
    # For endpoints usable both anonymously and authenticated (e.g. /routes/compute)
    if creds is None:
        return None
    return await get_current_user(creds)

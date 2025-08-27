from fastapi import Header, HTTPException
from .storage import user_get

async def get_current_user(x_session_token: str = Header(..., alias="X-Session-Token")):
    user = await user_get(x_session_token)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid or expired session token")
    return user

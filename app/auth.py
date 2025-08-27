from fastapi import APIRouter, HTTPException
from .models import LoginReq, LoginDemoReq
from .storage import user_upsert, user_get
from .config import settings

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/login-demo")
async def login_demo(req: LoginDemoReq):
    """Demo login that mints a session token (no signature). Available only in DEMO_MODE."""
    if not settings.DEMO_MODE:
        raise HTTPException(status_code=403, detail="login-demo disabled when DEMO_MODE=0")
    await user_upsert(req.address.lower(), req.desired_role)
    return {"token": req.address.lower(), "role": req.desired_role}

# (Optional) Real signature-based login could be added here using eth_account.

from fastapi import APIRouter, Depends

from app.dependencies import verify_token

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.get("/verify")
async def verify(_=Depends(verify_token)):
    return {"status": "ok"}

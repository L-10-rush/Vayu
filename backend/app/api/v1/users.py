"""
/api/v1/users — profile + preferences (pollution sensitivity, home city).
Auth-protected; Supabase Auth owns identity, this just manages `profiles`.
"""
from fastapi import APIRouter, Depends

from app.core.security import get_current_user
from app.schemas.user import ProfileOut, ProfileUpdate

router = APIRouter()


@router.get("/me", response_model=ProfileOut)
async def get_my_profile(user=Depends(get_current_user)):
    # TODO: fetch profiles row by user["sub"]
    raise NotImplementedError


@router.patch("/me", response_model=ProfileOut)
async def update_my_profile(payload: ProfileUpdate, user=Depends(get_current_user)):
    # TODO: upsert into profiles
    raise NotImplementedError


@router.get("/me/routes")
async def my_route_history(user=Depends(get_current_user)):
    # TODO: query routes WHERE user_id = ... AND is_saved = true
    raise NotImplementedError

from fastapi import APIRouter, Depends, HTTPException, status

from app.auth.firebase_middleware import get_current_user
from app.dependencies import get_user_service
from app.services.user_service import UserService

router = APIRouter(prefix="/api/v1/users", tags=["users"])


@router.get("/me/export")
async def export_user_data(
    current_user: dict = Depends(get_current_user),  # noqa: B008
    user_service: UserService = Depends(get_user_service),  # noqa: B008
):
    """Export all user data (GDPR Article 20 — Right to Data Portability)."""
    data = await user_service.export_user_data(current_user["uid"])
    if not data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    return data


@router.delete("/me")
async def delete_user_account(
    current_user: dict = Depends(get_current_user),  # noqa: B008
    user_service: UserService = Depends(get_user_service),  # noqa: B008
):
    """Delete user account and all associated data (GDPR Article 17 — Right to Erasure)."""
    user = await user_service.get_user(current_user["uid"])
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    await user_service.delete_user(current_user["uid"])
    return {"message": "Account and all associated data have been deleted"}

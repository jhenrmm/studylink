"""User profile routes."""
from fastapi import APIRouter, Depends, HTTPException, Response, status

from backend.database import get_db
from backend.dependencies import get_current_user
from backend.models import AccountDelete, UserOut
from backend.security import verify_password

router = APIRouter(tags=["users"])


@router.get("/me", response_model=UserOut)
def read_users_me(current_user: dict = Depends(get_current_user)):
    """Return the profile of the currently authenticated user."""
    return {"email": current_user["email"], "created_at": current_user["created_at"]}


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
def delete_users_me(
    account_in: AccountDelete,
    current_user: dict = Depends(get_current_user),
    db=Depends(get_db),
):
    """Delete the authenticated user's account after confirming the password."""
    with db.cursor() as cur:
        cur.execute(
            "SELECT password_hash FROM users WHERE id = %s",
            (current_user["id"],),
        )
        user = cur.fetchone()

        if user is None or not verify_password(account_in.password, user["password_hash"]):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Senha incorreta.",
            )

        cur.execute("DELETE FROM users WHERE id = %s", (current_user["id"],))

    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)

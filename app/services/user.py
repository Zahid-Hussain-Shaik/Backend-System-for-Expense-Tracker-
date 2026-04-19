
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.core.security import verify_password, create_access_token
from app.repositories.user import UserRepository
from app.schemas.user import UserCreate
from app.models.user import User
from app.core.config import settings
from datetime import timedelta

class UserService:
    def __init__(self, db: Session):
        self.user_repo = UserRepository(db)

    def register_user(self, user_create: UserCreate) -> User:
        db_user = self.user_repo.get_user_by_email(user_create.email)
        if db_user:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
        return self.user_repo.create_user(user_create)

    def authenticate_user(self, email: str, password: str) -> User | None:
        user = self.user_repo.get_user_by_email(email)
        if not user or not verify_password(password, user.hashed_password):
            return None
        return user

    def create_user_access_token(self, user: User) -> str:
        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        return create_access_token(
            data={"sub": user.email},
            expires_delta=access_token_expires
        )

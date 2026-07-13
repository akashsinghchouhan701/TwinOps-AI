from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.deps import get_current_user
from app.core.security import create_access_token
from app.db.session import get_db
from app.models.core import User
from app.schemas.auth import Token, UserCreate, UserRead
from app.services.audit_service import log_action
from app.services.auth_service import authenticate_user, register_user

router = APIRouter(prefix="/auth", tags=["auth"])
settings = get_settings()


@router.post("/register", response_model=UserRead, status_code=201)
async def register(payload: UserCreate, db: AsyncSession = Depends(get_db)) -> User:
    user = await register_user(db, payload)
    await log_action(db, actor_id=user.id, action="user.register", entity_type="users", entity_id=user.id)
    return user


@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db),
) -> Token:
    """
    Uses the standard OAuth2 password-flow form (`username` + `password`
    fields) so this endpoint works directly with the Swagger UI's built-in
    'Authorize' button — `username` is the user's email.
    """
    user = await authenticate_user(db, form_data.username, form_data.password)
    token = create_access_token(subject=str(user.id), role=user.role)
    await log_action(db, actor_id=user.id, action="user.login", entity_type="users", entity_id=user.id)
    return Token(access_token=token, expires_in_minutes=settings.jwt_expire_minutes)


@router.get("/me", response_model=UserRead)
async def me(current_user: User = Depends(get_current_user)) -> User:
    return current_user

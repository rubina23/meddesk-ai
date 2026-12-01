from app.modules.auth.models import User
from app.modules.auth.repositories import UserRepository
from app.modules.auth.schemas import TokenResponse, UserLoginRequest, UserRegisterRequest
from app.shared.exceptions import ConflictError, UnauthorizedError
from app.shared.security import create_access_token, hash_password, verify_password


class AuthService:
    def __init__(self, repository: UserRepository) -> None:
        self.repository = repository

    async def register_user(self, payload: UserRegisterRequest) -> User:
        existing = await self.repository.get_by_email(payload.email)
        if existing is not None:
            raise ConflictError("An account with this email already exists.")

        hashed = hash_password(payload.password)
        return await self.repository.create(
            full_name=payload.full_name,
            email=payload.email,
            hashed_password=hashed,
            role=payload.role,
        )

    async def authenticate_user(self, payload: UserLoginRequest) -> TokenResponse:
        user = await self.repository.get_by_email(payload.email)
        if user is None or not verify_password(payload.password, user.hashed_password):
            raise UnauthorizedError("Invalid email or password.")

        token = create_access_token(user_id=user.id)
        return TokenResponse(access_token=token)
    
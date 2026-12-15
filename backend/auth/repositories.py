from collections.abc import Sequence
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import select

from backend.auth.models import User
from backend.infrastructures.postgresql import BaseRepository


class UserRepository(BaseRepository):
    async def create(self, data: dict[str, Any]) -> User:
        user = User(**data)
        self.session.add(user)
        await self.session.flush()
        return user

    async def list(self) -> Sequence[User]:
        query = select(User).order_by(User.id)
        users = await self.session.scalars(query)
        return users.all()

    async def get_by_email(self, email: str) -> User | None:
        query = select(User).where(User.email == email)
        return await self.session.scalar(query)

    async def get_by_id(self, id: int) -> User | None:
        return await self.session.get(User, id)

    async def get_inactive(
        self, limit: int, inactive_before: datetime
    ) -> Sequence[User]:
        query = (
            select(User)
            .where(
                User.is_active.is_(False),
                User.inactive_at.is_not(None),
                User.inactive_at <= inactive_before,
            )
            .order_by(User.inactive_at)
            .limit(limit)
        )
        users = await self.session.scalars(query)
        return users.all()

    async def update(self, user: User, data: dict[str, Any]) -> User:
        for key, value in data.items():
            if not hasattr(User, key):
                raise AttributeError(f"User has no field {key!r}")
            setattr(user, key, value)
        await self.session.flush()
        return user

    async def delete(self, user: User, is_soft: bool) -> None:
        if is_soft:
            await self.update(
                user, {"is_active": False, "inactive_at": datetime.now(UTC)}
            )
        else:
            await self.session.delete(user)
            await self.session.flush()

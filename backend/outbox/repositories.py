from collections.abc import Sequence
from typing import Any

from sqlalchemy import select

from backend.infrastructures.postgresql import BaseRepository
from backend.outbox.models import Outbox


class OutboxRepository(BaseRepository):
    async def create(self, data: dict[str, Any]) -> Outbox:
        outbox = Outbox(**data)
        self.session.add(outbox)
        await self.session.flush()
        return outbox

    async def find_unprocessed(self, *, limit: int = 10) -> Sequence[Outbox]:
        query = (
            select(Outbox)
            .where(Outbox.processed_at.is_(None))
            .order_by(Outbox.created_at)
            .limit(limit)
            .with_for_update(skip_locked=True)
        )
        return (await self.session.scalars(query)).all()

    async def update(self, outbox: Outbox, data: dict[str, Any]) -> Outbox:
        for key, value in data.items():
            if not hasattr(Outbox, key):
                raise AttributeError(f"Outbox has no field {key!r}")
            setattr(outbox, key, value)
        await self.session.flush()
        return outbox

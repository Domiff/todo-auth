from collections.abc import Sequence
from typing import Any

from sqlalchemy import select

from backend.outbox.models import Outbox
from backend.infrastructures.postgresql import BaseRepository


class OutboxRepository(BaseRepository):
    async def create(self, data: dict[str, Any]) -> Outbox:
        outbox = Outbox(**data)
        self.session.add(outbox)
        await self.session.flush()
        return outbox

from datetime import datetime

from sqlalchemy import DateTime
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import JSONB

from backend.infrastructures.postgresql import Base


class Outbox(Base):
    __tablename__ = "outbox"

    event_type: Mapped[str]
    routing_key: Mapped[str]
    payload: Mapped[dict] = mapped_column(JSONB)
    processed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    def __str__(self) -> str:
        status = "sent" if self.processed_at else "pending"
        return f"{self.event_type} #{self.id} ({status})"

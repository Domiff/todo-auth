from datetime import datetime

from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from backend.infrastructures.postgresql import Base


class User(Base):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(75), unique=True)
    password: Mapped[str]
    tg_id: Mapped[int] = mapped_column(unique=True, nullable=True)
    is_active: Mapped[bool] = mapped_column(default=True)
    is_superuser: Mapped[bool] = mapped_column(default=False)
    inactive_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    def __str__(self) -> str:
        return self.email

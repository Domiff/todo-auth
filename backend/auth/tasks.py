from datetime import UTC, datetime, timedelta

from backend.core.logging import get_logger
from backend.core.settings import settings
from backend.infrastructures.taskiq import broker
from backend.infrastructures.postgresql import session_maker
from backend.outbox.repositories import OutboxRepository
from backend.auth.repositories import UserRepository
from backend.auth.schemas import UserSchema, UserEventType, UserRoutingKey

logger = get_logger(__name__)


@broker.task(
    schedule=[
        {
            "interval": timedelta(
                seconds=settings.auth.INACTIVE_USER_CLEANUP_INTERVAL_SECONDS
            )
        }
    ]
)
async def remove_user_task():
    async with session_maker() as session:
        try:
            user_repo = UserRepository(session)
            outbox_repo = OutboxRepository(session)
            inactive_before = datetime.now(UTC) - timedelta(
                seconds=settings.auth.INACTIVE_USER_RETENTION_SECONDS
            )
            users = await user_repo.get_inactive(
                settings.auth.INACTIVE_USER_CLEANUP_BATCH_SIZE,
                inactive_before,
            )

            for user in users:
                user_schema = UserSchema.model_validate(user)
                await user_repo.delete(user=user, is_soft=False)
                event = await outbox_repo.create(
                    {
                        "event_type": UserEventType.DELETED,
                        "routing_key": UserRoutingKey.DELETED,
                        "payload": user_schema.model_dump(mode="json"),
                    }
                )
                logger.info(
                    "Created outbox event for hard-deleted inactive user",
                    extra={
                        "outbox_id": event.id,
                        "event_type": event.event_type,
                        "routing_key": event.routing_key,
                        "user_id": user.id,
                    },
                )
            await session.commit()
        except Exception:
            logger.exception("Inactive user cleanup batch failed")
            await session.rollback()

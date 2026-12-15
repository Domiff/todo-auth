from datetime import UTC, datetime

from backend.core.logging import get_logger
from backend.infrastructures.postgresql import session_maker
from backend.infrastructures.rabbitmq import Event, publish
from backend.outbox.repositories import OutboxRepository

logger = get_logger(__name__)


async def publish_outbox(exchange_name: str):
    async with session_maker() as session:
        try:
            outbox_repo = OutboxRepository(session)
            events = await outbox_repo.find_unprocessed(limit=10)

            for event in events:
                payload = event.payload
                await publish(
                    Event(
                        type=event.event_type,
                        subject=f"users/{payload['id']}",
                        data=payload,
                    ),
                    routing_key=event.routing_key,
                    exchange_name=exchange_name,
                )
                await outbox_repo.update(event, {"processed_at": datetime.now(UTC)})

                logger.info(
                    "Published outbox event",
                    extra={
                        "outbox_id": event.id,
                        "event_type": event.event_type,
                        "routing_key": event.routing_key,
                        "user_id": payload["id"],
                    },
                )
            await session.commit()
            logger.info("Outbox relay batch committed", extra={"count": len(events)})
        except Exception:
            logger.exception("Outbox relay batch failed")
            await session.rollback()

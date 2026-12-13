from datetime import datetime, UTC

from sqlalchemy import select

from backend.core.logging import get_logger
from backend.infrastructures.postgresql import session_maker
from backend.infrastructures.rabbitmq import Event, publish
from backend.outbox.models import Outbox

logger = get_logger(__name__)


async def publish_outbox(exchange_name: str):
    async with session_maker() as session:
        try:
            result = await session.execute(
                select(Outbox)
                .where(Outbox.processed_at.is_(None))
                .order_by(Outbox.created_at)
                .limit(10)
                .with_for_update(skip_locked=True)
            )
            events = result.scalars().all()
    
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
                event.processed_at = datetime.now(tz=UTC)
                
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

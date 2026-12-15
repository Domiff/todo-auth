import asyncio
import json
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from typing import Any
from uuid import UUID, uuid4

from aio_pika import DeliveryMode, Message, connect_robust
from aio_pika.abc import AbstractChannel, AbstractRobustConnection

from backend.core.logging import get_logger
from backend.core.settings import settings

logger = get_logger(name=__name__)

connection: AbstractRobustConnection | None = None
channel: AbstractChannel | None = None
lock = asyncio.Lock()

EXCHANGE = "todo.users"


def to_json_value(value: object) -> str:
    if isinstance(value, UUID):
        return str(value)
    if isinstance(value, datetime):
        return value.isoformat()
    raise TypeError(f"{type(value).__name__} is not JSON serializable")


@dataclass(frozen=True, kw_only=True)
class Event:
    type: str
    data: dict[str, Any]
    specversion: str = "1.0"
    id: UUID = field(default_factory=uuid4)
    source: str = "todo-auth"
    time: datetime = field(default_factory=lambda: datetime.now(UTC))
    subject: str | None = None
    datacontenttype: str = "application/json"

    def to_bytes(self) -> bytes:
        return json.dumps(asdict(self), default=to_json_value).encode()


async def connect() -> None:
    global connection, channel

    async with lock:
        if connection is None or connection.is_closed:
            connection = await connect_robust(url=settings.rabbitmq.url)
        if channel is None or channel.is_closed:
            channel = await connection.channel()

    logger.info("Connected to RabbitMQ")


async def disconnect() -> None:
    global connection, channel

    if connection is not None and not connection.is_closed:
        await connection.close()
    connection = channel = None

    logger.info("Disconnected from RabbitMQ")


def get_channel() -> AbstractChannel:
    if channel is None or channel.is_closed:
        raise RuntimeError("RabbitMQ is not connected")
    return channel


async def publish(event: Event, routing_key: str, exchange_name: str) -> None:
    ch = get_channel()
    exchange = await ch.get_exchange(name=exchange_name, ensure=False)

    await exchange.publish(
        routing_key=routing_key,
        message=Message(body=event.to_bytes(), delivery_mode=DeliveryMode.PERSISTENT),
    )

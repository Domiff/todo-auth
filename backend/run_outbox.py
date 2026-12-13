import asyncio

from backend.core.logging import setup_logging
from backend.outbox.relay import publish_outbox
from backend.infrastructures.rabbitmq import EXCHANGE, connect, disconnect

POLL_INTERVAL_SEC = 5


async def main():
    await connect()
    try:
        while True:
            try:
                await publish_outbox(exchange_name=EXCHANGE)
            except asyncio.CancelledError:
                raise
            except Exception:
                pass
            await asyncio.sleep(POLL_INTERVAL_SEC)
    finally:
        await disconnect()


if __name__ == "__main__":
    setup_logging()
    asyncio.run(main())

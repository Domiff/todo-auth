from taskiq import SmartRetryMiddleware, TaskiqEvents, TaskiqScheduler, TaskiqState
from taskiq.schedule_sources import LabelScheduleSource
from taskiq_aio_pika import AioPikaBroker, Exchange, Queue

from backend.core.logging import get_logger, setup_logging
from backend.core.settings import settings

logger = get_logger(__name__)

TASKS_EXCHANGE = "todo.auth.tasks"
TASKS_QUEUE = "todo.auth.tasks"
TASKS_DEAD_LETTER_QUEUE = "todo.auth.tasks.dlq"
TASKS_DELAY_QUEUE = "todo.auth.tasks.delay"


broker = AioPikaBroker(
    settings.rabbitmq.url,
    qos=1,
    exchange=Exchange(name=TASKS_EXCHANGE),
    task_queues=[Queue(name=TASKS_QUEUE)],
    dead_letter_queue=Queue(name=TASKS_DEAD_LETTER_QUEUE),
    delay_queue=Queue(name=TASKS_DELAY_QUEUE),
).with_middlewares(
    SmartRetryMiddleware(
        default_retry_count=settings.taskiq.TASKIQ_RETRY_COUNT,
        default_delay=settings.taskiq.TASKIQ_RETRY_DELAY,
        use_jitter=True,
        use_delay_exponent=True,
        max_delay_exponent=120,
    )
)

scheduler = TaskiqScheduler(
    broker=broker,
    sources=[LabelScheduleSource(broker)],
)


@broker.on_event(TaskiqEvents.WORKER_STARTUP)
async def startup(state: TaskiqState) -> None:
    setup_logging()
    logger.info("Taskiq worker started")

from redis import Redis
from rq import Queue
from taskflow.config import settings

def get_redis() -> Redis:
    return Redis.from_url(settings.redis_url)

def get_queue() -> Queue:
    return Queue("taskflow", connection=get_redis(), default_timeout=300)

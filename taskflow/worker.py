from redis import Redis
from rq import Worker, Queue
from taskflow.config import settings

def main():
    connection = Redis.from_url(settings.redis_url)
    worker = Worker([Queue("taskflow", connection=connection)], connection=connection)
    worker.work()

if __name__ == "__main__":
    main()

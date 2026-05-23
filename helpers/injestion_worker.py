from services.services_redis_worker.service_redis_worker import RedisWorkerService
from core.logger import LogManager

logger = LogManager()
injestion_worker = RedisWorkerService(logger)


def start_worker():
    logger.info("Starting the worker loop!")
    injestion_worker.injestion_worker_loop()


start_worker()
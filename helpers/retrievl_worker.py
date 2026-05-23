from services.services_redis_worker.service_redis_worker import RedisWorkerService
from core.logger import LogManager

logger = LogManager()
retrieval_worker = RedisWorkerService(logger)


def start_worker():
    logger.info("Starting the retrievel worker loop!")
    retrieval_worker.retrivel_worker_loop()


start_worker()
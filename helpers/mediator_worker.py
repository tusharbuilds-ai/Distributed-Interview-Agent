from core.logger import LogManager
from services.services_mediator.service_mediator import MediatorService

mediator_service = MediatorService(logger=LogManager())

logger = LogManager()



def start_mediator_worker():
    mediator_service.mediator_worker_loop()


start_mediator_worker()
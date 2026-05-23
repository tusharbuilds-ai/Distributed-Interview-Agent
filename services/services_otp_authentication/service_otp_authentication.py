import json

from services.services_session_manager.service_session_manager import ServiceSessionManager
from models.users.model_user import OTPAuthModel
session_manager = ServiceSessionManager()

class OTPAuthenticationService:
    def __init__(self,logger,redis_service):
        self.logger = logger
        self.redis_service = redis_service
        self.session_manager = ServiceSessionManager()


    def auth(self,data:OTPAuthModel):
        self.logger.info(f"otp:{data.email}")
       
        self.logger.info(f"Running command otp:{data.email}")

        get_stored = self.redis_service.get(f"otp:{data.email}")


        if get_stored and get_stored.decode() == data.otp:
            session = self.session_manager.create_session(data.user_id)
            self.redis_service.add_to_active_session(data.user_id,json.dumps(session))
            return True
        else:
            return False


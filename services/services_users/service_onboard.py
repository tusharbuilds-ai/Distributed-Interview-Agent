import json
from models.users.model_user import UserModel
from helpers.user_repository import UserRepository
from services.services_session_manager.service_session_manager import ServiceSessionManager
 
service_manager = ServiceSessionManager()


class OnBoardUser:
    def __init__(self,user_repository:UserRepository,logger):

        self.logger = logger
        self.repo = user_repository



    async def onboard_user(self,
                           payload:UserModel,redis_service):
        try:

            self.logger.info(payload)
            
            user_id = self.repo.create(payload)

            new_session = service_manager.create_session(user_id)

            redis_service.add_to_active_session(user_id,json.dumps(new_session))


            

            return {"id":user_id,"session_id":new_session}
        
        except Exception as ErrorInUserOnboard:
            
            self.logger.error(ErrorInUserOnboard)
            
            return{"status":"failed","message":str(ErrorInUserOnboard)}
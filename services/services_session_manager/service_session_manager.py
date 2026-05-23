import uuid,datetime
class ServiceSessionManager:
    def create_session(self,user_id:str):
        session_id = str(uuid.uuid4())

        session = {
            "session_id":session_id,
            "user_id":user_id,
            "status":"ACTIVE",
            "created_at":str(datetime.time())
        }

        return session

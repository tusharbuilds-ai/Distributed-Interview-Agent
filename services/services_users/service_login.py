from models.users.model_user import LoginUserModel
from helpers.otp_generator import generate_otp
from services.services_session_manager.service_session_manager import ServiceSessionManager

class LoginService:
    def __init__(self,logger,firebase_service,redis_service):
        self.logger = logger
        self.firebase_service = firebase_service
        self.redis_service = redis_service
        self.session_manager = ServiceSessionManager()
        
    
    def check_email_and_generate_otp(self,payload:LoginUserModel):
        try:
            self.logger.info(f"Email received -> {payload}")

            result = self.firebase_service.users_ref.order_by_child("email").equal_to(payload.email).get()

            if result:

                firebase_user_id = list(result.keys())[0]

                self.logger.info(f"Found user id: {firebase_user_id}")

                check_existing_session = self.redis_service.check_active_session(firebase_user_id)
            

                self.logger.info(f"Checking existing session : {check_existing_session}")

                if check_existing_session:
                    self.logger.info(f"Session already active for the user is : {firebase_user_id}")
                    
                    return {
                        "found":True,
                        "active_session":True,
                        "active_session_deatils":check_existing_session.decode(),
                        "user_info":firebase_user_id,
                        "message":"Session already active. Please use the existing session or wait for it to expire.",
                    }

                OneTimePassword = generate_otp()

                self.redis_service.setexp(payload.email,300,OneTimePassword)

                return {
                    "found":True,
                    "active_session":False,
                    "user_info":firebase_user_id,
                    "OTP":OneTimePassword,
                }
            else:
                return False
        except Exception as error:
            self.logger.warning(str(error))
from services.services_database.service_db import Firebase_Service
from models.users.model_user import UserModel

class UserRepository:
    def __init__(self,firebase_service:Firebase_Service,logger):
        self.logger = logger
        self.users_ref = firebase_service.users_ref

    def create(self,user:UserModel) ->str:
        try:
            new_ref = self.users_ref.push(user.dict())
            self.logger.info(f"User {new_ref} created !")
            return new_ref.key
        except Exception as UserCreationError:
            self.logger.warning(f"user {new_ref} is not created | error -> {UserCreationError}")

            
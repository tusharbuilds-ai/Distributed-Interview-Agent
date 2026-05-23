import os
import pathlib
import firebase_admin
from firebase_admin import credentials,db
from dotenv import load_dotenv

load_dotenv()

class Firebase_Service:
    def __init__(self,logger):

        self.logger = logger
        
        try:

            cread = credentials.Certificate(
            {
                "type":"service_account",
                "project_id":os.getenv("FIREBASE_PROJECT_ID"),
                "client_email":os.getenv("FIREBASE_CLIENT_EMAIL"),
                "private_key":os.getenv("FIREBASE_PRIVATE_KEY").replace("\\n","\n"),
                "token_uri": "https://oauth2.googleapis.com/token"
            })
            firebase_admin.initialize_app(cread,{"databaseURL":os.getenv("FIREBASE_DATABASE_URL")})
            self.users_ref = db.reference("/users")
            self.logger.info("Database connected and reference stored")
        
        except Exception as FirebaseException:
            self.logger.error(str(FirebaseException))


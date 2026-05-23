import os,shutil
import uuid
from fastapi import UploadFile
from core import config

class StorageService:
    def __init__(self,environment,logger):
        self.logger = logger
        self.environment = environment

    

    def save_file(self,document:UploadFile):
        if self.environment =="local":
            ROOT_DIR = os.getcwd()
            DATA_DIR = os.path.join(ROOT_DIR,config.file_directory)

            os.makedirs(DATA_DIR,exist_ok=True)

        
            unique_id = uuid.uuid4()
            unique_file = f"{unique_id}_{document.filename}"

            file_path = os.path.join(
                DATA_DIR,
                unique_file
            )

            self.logger.info(f"{unique_file} created for uploade")

            with open(file_path,"wb") as buffer:
                shutil.copyfileobj(document.file,buffer)
            
            return file_path
        
        elif self.environment == "prod":
            return{
                "message":"Production code"
            }

    
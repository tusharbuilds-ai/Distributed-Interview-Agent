from pydantic import BaseModel

class TestUplodeModel(BaseModel):
    session_id:str
    user_id:str
    file_path:str
    file_name:str
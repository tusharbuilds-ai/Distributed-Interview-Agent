from pydantic import BaseModel

class InterviewModel(BaseModel):

    session_id:str
    user_id:str
    
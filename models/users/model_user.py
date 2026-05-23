from pydantic import BaseModel

class UserModel(BaseModel):
    first_name:str
    last_name:str
    email:str
    total_interview_mins:int

class LoginUserModel(BaseModel):
    email:str


class OTPAuthModel(BaseModel):
    email:str
    otp:str
    user_id:str
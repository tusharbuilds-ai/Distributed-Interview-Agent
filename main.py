#Fastapi Imports
from fastapi import FastAPI
import uvicorn
from fastapi.middleware.cors import CORSMiddleware
from services.services_redis.service_redis import RedisService
#Services Imports
from services.services_database.service_db import Firebase_Service
from services.services_users.service_onboard import OnBoardUser

#Helper Imports
from helpers.user_repository import UserRepository


#Core Imports
from core.logger import LogManager


#API Router import
from api.v1.api_v1 import api_router_v1

logger = LogManager()
firebase_Service = Firebase_Service(logger=logger)
user_repository = UserRepository(firebase_Service,logger)
onboard_service = OnBoardUser(user_repository,logger)
redis_connection = RedisService()


app = FastAPI(title="Interview application backend!")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,
)

app.include_router(api_router_v1,prefix="/api")

app.state.firebase_service = firebase_Service
app.state.onboard_service = onboard_service
app.state.redis_connection = redis_connection


@app.get("/")
def home():
    return {"status":"success"}


if __name__ == "__main__":
    uvicorn.run(app=app,host="0.0.0.0",port=8080)
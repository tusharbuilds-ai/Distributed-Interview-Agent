import json
import uuid 
from fastapi import APIRouter,Request
from fastapi import Request
from fastapi import UploadFile

from models.users.model_user import UserModel
from models.users.model_user import LoginUserModel
from models.retrievel.model_retrievel import RetrievalRequest

from services.services_rag.service_rag import RagService
from services.services_users.service_login import LoginService
from services.services_storage.service_storage import StorageService
from services.services_otp_authentication.service_otp_authentication import OTPAuthenticationService
from services.services_session_manager.service_session_manager import ServiceSessionManager

from models.users.model_user import OTPAuthModel

from core.rate_limit import RateLimit
from core import config
from core.logger import LogManager

request = Request



logger = LogManager()
rate_limiter = RateLimit()
rag = RagService(logger)
storage = StorageService(config.environment,logger)
session_creator = ServiceSessionManager()




router = APIRouter()
rag_router = APIRouter()
retrieval_router = APIRouter()
login_router = APIRouter()
otp_router = APIRouter()




@router.post("")
@rate_limiter.apply_rate_limit()
async def onboard(payload:UserModel,
                  request:Request):
    onboard_service = request.app.state.onboard_service
    result = await onboard_service.onboard_user(payload,request.app.state.redis_connection)
    return result


@rag_router.post("")
@rate_limiter.apply_rate_limit("20/minute")
async def upload_file (file:UploadFile,
                       request:Request):
    redis_conn = request.app.state.redis_connection
    path = storage.save_file(file)
    



    # Have to make the session receiver here before injesting into the queue
    user_id = "-OsqZvYKT8fdIISrEJkX"
    get_session = redis_conn.check_active_session(user_id)

    session = get_session.decode()

    
    payload = {
        "session_id":session["session_id"] ,
        "file":path.replace("//","/"),
        "filename":file.filename,
        "user_id":user_id
    }

    json_payload = json.dumps(payload)

    redis_conn.push(json_payload)


    return{
        "filepath":path
    }


@login_router.post("")
@rate_limiter.apply_rate_limit("20/minute")
async def login(payload:LoginUserModel,
                request:Request):
    login = LoginService(logger,request.app.state.firebase_service,request.app.state.redis_connection)
    result = login.check_email_and_generate_otp(payload)

    return result


@otp_router.post("")
@rate_limiter.apply_rate_limit("10/minute")
def authenticate_otp(data:OTPAuthModel,
                     request:Request):
    otp_auth = OTPAuthenticationService(logger=logger,redis_service=request.app.state.redis_connection)
    success = otp_auth.auth(data)
    return success


@retrieval_router.post("")
@rate_limiter.apply_rate_limit("20/minute")
def retrievel_answer(payload:RetrievalRequest,
                    request:Request):
    
    retrieval_id = uuid.uuid4()
    payload = {
            "query":payload.query,
            "user_id":payload.user_id,
            "session_id":payload.session_id,
            "top_k":5,
            "retrieval_id":str(retrieval_id)
            }

    redis_conn = request.app.state.redis_connection

    try:
        redis_conn.push_to_response_queue(json.dumps(payload))

        return{
            "message":"Query received. Answer will be sent shortly."
        }
    except Exception as e:
        logger.error(f"Error pushing to response queue: {str(e)}")
        return{
            "message":"Failed to process the query. Please try again later."
        }
        
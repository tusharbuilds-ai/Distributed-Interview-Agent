from fastapi import APIRouter,Request
from models.documents.model_document import TestUplodeModel
import json
import time

router = APIRouter()


@router.post("")
async def test_router(payload:TestUplodeModel,
                      request:Request): 
    redis_conn = request.app.state.redis_connection

    payload={
        "session_id":payload.session_id,
        "file_path":payload.file_path,
        "file_name":payload.file_name,
        "user_id":payload.user_id

    }

    json_payload = json.dumps(payload)
    time.sleep(0.01)  # Simulate some processing delay
    redis_conn.push(json_payload)

    return{
        "success":True,
        "queued":payload
    }
import json
from fastapi import APIRouter,Query,WebSocket
from core.rate_limit import RateLimit
from core.logger import LogManager

from services.services_agent.service_agent import AgentService

from models.interview.model_interview import InterviewModel

from datetime import datetime

from fastapi import Request

from core.connection_manager import connection_manager


logger = LogManager()
agent = AgentService(logger=logger)

rate_limiter = RateLimit()
router = APIRouter()

interview_router = APIRouter()

@router.post("")
@rate_limiter.apply_rate_limit()
async def ask_question_from_agents(
    request:Request,
    question = Query(...)
):
    result = await agent.chat_with_agent(question)
    return result


@interview_router.post("/start")
@rate_limiter.apply_rate_limit()

async def start_ai_interview(request:Request,
                             payload:InterviewModel):

    # We have to implement the seesion and user_id validation here for now we are just going to do a mock reponse of success so front can start websocket communication.
    
    
    #Getting a timestamp to assume the total time agent will take to complete the interview
    current_datetime = datetime.now()
    current_time = current_datetime.strftime("%H:%M:%S")
    
    return{
        "user_active":True,
        "can_start_session":True,
        "current_timestamp":current_time
    }



#Implementation of web socket for real time communication with the agent and the user

@interview_router.websocket("/ws/{session_id}")
async def websocket_interview(
    websocket:WebSocket,
    session_id:str
):
    print("WEBSOCKET HIT")
    
    await connection_manager.connect(
        session_id,
        websocket
    )

    redis_conn = websocket.app.state.redis_connection
    raw_payload={
        "session_id":session_id,
        "retries":0
    }

    payload = json.dumps(raw_payload)

    redis_conn.push_to_schedule_interview(payload)

    print("WEBSOCKET ACCEPTED")

    await connection_manager.send_message(
        session_id,
        "Hello from server"
    )

    while True:
        data = await  websocket.receive_text()
        print (data)

        await websocket.send_text(
            f"Server Received data {data}"
        )

       
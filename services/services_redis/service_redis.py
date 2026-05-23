from redis import Redis
import json

class RedisService:
    def __init__(self):
        self.redis_conn = Redis(
            host="localhost",
            port=6379
        )

    def push(self,payload:str):
        self.redis_conn.lpush(
            "injestion_queue",
            payload
        )
    
    def pop(self):
        return self.redis_conn.brpop(
            "injestion_queue"
        )
    
    def setexp(self, email:str,time:int,otp:int):
        self.redis_conn.setex(
            f"otp:{email}",
            time,
            otp
        )
    
    def get(self,key:str):
        return self.redis_conn.get(key)
    

    def add_to_active_session(self,user_id,session):
        self.redis_conn.setex(
            f"user:{user_id}",
            86400,
            session,
        )
    
    def check_active_session(self,user_id):
        return self.redis_conn.get(
            f"user:{user_id}"
        )
    
    def push_to_dlq(self,payload:str):
        self.redis_conn.lpush(
            "dlq",
            payload
        )


    def push_to_response_queue(self,payload:str):
        self.redis_conn.lpush(
            "response_queue",
            payload
        )
    
    def pop_from_response_queue(self):
        return self.redis_conn.brpop(
            "response_queue"
        )
    
    def push_to_schedule_interview(self,payload:str):
        self.redis_conn.lpush(
            "scheduled_interview_queue",
            payload
        )
    
    def pop_item_from_schedule_interview(self):
        return self.redis_conn.brpop(
            "scheduled_interview_queue"
        )

    def get_current_interview_state(self,session_id):
        return self.redis_conn.get(
            f"interview_state:{session_id}"
        )

    def set_current_interview_state(
            self,
            session_id,
            state:dict
            ):
        self.redis_conn.set(
            f"interview_state:{session_id}",
            json.dumps(state)
            
        )


redis_conn_service = RedisService()
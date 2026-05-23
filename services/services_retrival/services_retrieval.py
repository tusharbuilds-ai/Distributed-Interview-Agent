import uuid
import json
from services.services_redis.service_redis import redis_conn_service
from core.logger import logger

class RetrievalService:

    def __init__(self):
        self.top_k = 5,
        self.retrieval_id = str(uuid.uuid4)

    def push_to_response_answer_queue(self,query:str,session_id:str,user_id:str):

          payload = {
            "query":query,
            "user_id":user_id,
            "session_id":session_id,
            "top_k":self.top_k,
            "retrieval_id":self.retrieval_id
            }
          
          try: 
            logger.info(f"Pushing the payload into the queue-> {payload} ")   
            redis_conn_service.push_to_response_queue(json.dumps(payload))
          except Exception as ErrorInPushingResponseToQueue:
              logger.warning(f"Cannot push into the worker queue due to -> {ErrorInPushingResponseToQueue}")
              
          

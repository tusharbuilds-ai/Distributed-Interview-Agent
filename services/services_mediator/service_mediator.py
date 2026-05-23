import json
from core.connection_manager import connection_manager
from services.services_redis.service_redis import redis_conn_service
from services.services_retrival.services_retrieval import RetrievalService

from services.services_mediator.service_event_consumer_one_chunk_retrievel import EVENT_ONE_ChunkRetrievalService

from services.services_mediator.service_event_consumer_two_talk_with_AI_Layer import EVENT_TWO_TalkWithAILayerService

class MediatorService:
    def __init__(self,logger):
        self.logger = logger
        self.redis = redis_conn_service
        self.retriver = RetrievalService()
        self.user = "test-user-001"

        self.event_consumer_one_chunk_retriever = EVENT_ONE_ChunkRetrievalService(self.logger,self.redis,self.retriver)
        
        self.event_consumer_two_talk_to_ai_layer = EVENT_TWO_TalkWithAILayerService(self.logger,self.redis)

    def mediator_worker_loop(self):
        while True:
            item = self.redis.pop_item_from_schedule_interview()
            query,raw_payload = item

            self.logger.info(f"Raw payload ->{raw_payload}")
            payload = json.loads(raw_payload.decode())
            self.logger.info(f"Processed Payload -> {payload}")

            
            #Retrieving chunks if interview state does't exist
            self.event_consumer_one_chunk_retriever.retrieve_chunks(session_id=payload["session_id"],user_id=self.user)


            #Talk with AI Agent to form the first set of initial question
            self.event_consumer_two_talk_to_ai_layer.generate_summary_for_user_chunks(session_id=payload["session_id"])

            





            

        

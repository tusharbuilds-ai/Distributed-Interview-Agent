import json
import traceback
from services.services_redis.service_redis import RedisService
from services.services_rag.service_rag import RagService
from services.services_rag.service_retrievel import RetrievalService
from core.logger import LogManager

logger = LogManager()
rag = RagService(logger)

class RedisWorkerService:
    def __init__(self,logger):
        self.logger = logger
        self.redis_client = RedisService()
        self.rag = rag
        self.retrivel = RetrievalService()
    

    def retrivel_worker_loop(self):
        while True:
            self.logger.info("Inside the retrievel worker loop!!")
            item = self.redis_client.pop_from_response_queue()
            self.logger.info(f"Item popped from retrievel queue -> {item}")
            
            queue_name,raw_payload = item
            
            self.logger.info(f"Raw payload -> {raw_payload}")
            payload = json.loads(raw_payload.decode())
            self.logger.info(f"Processed Payload -> {payload}")
            
            try:
                self.logger.info(f"Data type of payload {type(payload)}")
                self.logger.info(f"Working on the {payload}")
                chunks = self.retrivel.retrievel_answer(payload)
                self.logger.info(f"Retrieved chunks -> {chunks}")

                self.logger.info("Adding chunks to redis store")
                
                self.redis_client.set_current_interview_state(
                    
                    session_id=payload["session_id"],
                    state={
                        "chunks":chunks,
                        "history":[],
                        "status":"CHUNKS READY"
                    }
                )

            
            except Exception as ErrorInRetrivelWorker:
                self.logger.error(traceback.format_exc())
                

    def injestion_worker_loop(self):
        while True:

            logger.info("Inside the worker loop!!")
            item = self.redis_client.pop()

            queue_name,raw_payload = item

            payload = json.loads(raw_payload.decode())
            
            self.logger.info(f"{payload}")
            self.logger.warning(f"Poping the item from queue: {item}")

            try:
                result = self.rag.build_document_rag(payload)
                if result:
                    self.logger.info(f"File path sent to build_document_rag is : {result}")
                else:
                    self.logger.info("Error in the actual injestion service.. look above log !!")

            except Exception as FileisCorruptedError:
                self.logger.error(f"Error in building RAG for the file: {payload['file_path']} | Error => {FileisCorruptedError}")
                self.redis_client.push_to_dlq(raw_payload)
                self.logger.info(f"Pushed the payload to DLQ: {raw_payload}")
                
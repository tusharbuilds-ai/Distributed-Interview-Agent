from core.config import Setting
message = Setting.STARTER_MESSAGE


class EVENT_ONE_ChunkRetrievalService:
    def __init__(self,logger,redis_conn,retriever):
        self.logger = logger
        self.redis_conn = redis_conn
        self.retriever = retriever
        self.query= message
    

    def retrieve_chunks(self,session_id:str,user_id:str):
        self.logger.info("Checking for the existing interview state of the user !!")
        if self.redis_conn.get_current_interview_state(session_id):
            self.logger.info("Current intervoew session exists for the user returning..")
        
        else:
            self.logger.info("Fresh interview has to be made featching the session chunks !!")

            self.retriever.push_to_response_answer_queue(self.query,session_id,"test-user-002")

            return



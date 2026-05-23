import json
from services.services_agent.service_agent import AgentService

class EVENT_TWO_TalkWithAILayerService:
    def __init__(self,logger,redis_conn):
        self.logger = logger
        self.redis_conn = redis_conn
        self.max_retries = 3
        self.current_coount=3
        self.interview_agent=AgentService(self.logger)




    def try_to_retieve_interview_state(self, session_id:str, current_try_count:int):
        if self.max_retries < current_try_count:
            return "No chunks available"
        else:
            return self.redis_conn.get_current_interview_state(
                session_id=session_id
            )

    def generate_summary_for_user_chunks(self,session_id:str):
        try:
            state = self.try_to_retieve_interview_state(session_id,self.current_coount)
            if state:
                #Talk to AI Layer
                raw_payload = state

                payload = json.loads(raw_payload.decode())
                
                self.logger.info(f"Received payload from interview session => {payload}")

                chunks = payload["chunks"]["documents"][0]

                combined_text = "\n\n".join(chunks)
                
                self.logger.info(f"Chunks list => \n {combined_text}")
               
                try:
                    self.logger.info("Talking to the AI Layer")
                    response = self.interview_agent.chat_with_agent(combined_text)
                    self.logger.info(f"Response from agent => {response}")
                
                except Exception as ErrorInAIQuestionGeneration:
                    self.logger.warning(f"Agent can not form question set for user session => {session_id}")
                    return False

            
            else:
                state = self.try_to_retieve_interview_state(session_id,self.current_coount-1)
        except Exception  as ErrorInRetrievalOfState:
            self.logger.warning({ErrorInRetrievalOfState})
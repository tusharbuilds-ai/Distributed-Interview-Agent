from google import genai
from dotenv import load_dotenv
from core import config

load_dotenv()

client = genai.Client()

class AgentService:
    def __init__(self,logger):
        self.logger = logger
        self.agent = client

    
    def chat_with_agent(self,question:str)->str:
        try:
            response = self.agent.models.generate_content(
                model=config.gemini_model_name,
                contents=f"You are a senior interviwer you job is to returns a set of 5 question from this summary {question} "
            )
            self.logger.info("Model working perfectly, Preparing for the reponse.")
            return{
                "result": response.text
            }
        except Exception as ErrorInAgentService:
            self.logger.error(f"Error caught in Agent Service | Error -> {ErrorInAgentService}")
            return {
                "result":f"Error while communicating with the agent | Error -> {ErrorInAgentService}"
            }


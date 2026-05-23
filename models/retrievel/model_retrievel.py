from pydantic import BaseModel

class RetrievalRequest(BaseModel):
    query: str
    session_id: str
    user_id: str
    top_k: int = 5

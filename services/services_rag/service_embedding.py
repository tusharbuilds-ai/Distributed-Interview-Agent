from sentence_transformers import SentenceTransformer
from core.logger import LogManager
class EmbeddingService:
    def __init__(self):
        self.model = SentenceTransformer(
            "sentence-transformers/all-MiniLM-L6-v2",
            device="cuda"
        )
        self.logger = LogManager()


    def generate_query_embedding(self,query:str):
          try:
            self.logger.info(f"Query type in embedding function -> {type(query)}")
            embedded_question = self.model.encode(query)
            return embedded_question.tolist()
          
          except Exception as ErrorInEmbedding:
               self.logger.info(ErrorInEmbedding)
        
    def generate_encoding(self,documents):
                embedded_documents = []

                for doc in documents:
                    chunk = doc['chunk']

                    embedding = self.model.encode(chunk).tolist()

                    embedded_documents.append({
                        "chunk":chunk,
                        "embedding":embedding,
                        "metadata":doc['metadata']
                    })

                return embedded_documents
        
        
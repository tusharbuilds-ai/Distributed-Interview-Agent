from services.services_rag.service_vector_store import VectorStoreService
from services.services_rag.service_embedding import EmbeddingService
from core.logger import LogManager



class RetrievalService:
    def __init__(self):
        self.logger = LogManager()
        self.vector_store = VectorStoreService(self.logger)
        self.embedding_service = EmbeddingService()
    
    def retrievel_answer(self, payload:dict):
        query = payload["query"]
        print(query)
        user_id = payload["user_id"]
        session_id = payload["session_id"]
        top_k = 5
        retrieval_id = payload["retrieval_id"]


        try:
            self.logger.info(f"{type(query)}")
            query_embedding = self.embedding_service.generate_query_embedding(str(query))
            self.logger.info(f"Generated embedding for query: {query} | embedding: {query_embedding}")
        
        except Exception as ErrorInEmbedding:
            self.logger.error(f"Error in generating embedding for query: {query} - {str(ErrorInEmbedding)}")
            
        try:
            retrieved_chunks = self.vector_store.similarity_search(query_embedding, user_id,session_id,top_k)
            self.logger.info(f"Retrieved {len(retrieved_chunks)} chunks for query: {query} | chunks: {retrieved_chunks}")
       
        except Exception as ErrorInVectorStore:
            self.logger.error(f"Error in retrieving from vector store for query: {query} - {str(ErrorInVectorStore)}")
            retrieved_chunks = []
        return retrieved_chunks
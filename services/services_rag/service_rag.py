from fastapi import File
from services.services_rag.service_pdf_loader import PDFLoaderService
from services.services_rag.service_text_cleaner import TextCleanerService
from services.services_rag.service_chunking import ChunkingServices
from services.services_rag.service_embedding import EmbeddingService
from services.services_rag.service_vector_store import VectorStoreService

from services.services_redis.service_redis import RedisService

from models.documents.model_document import TestUplodeModel




class RagService:
    def __init__(self,logger):
        self.logger = logger
        self.redis_conn = RedisService()
        self.reader = PDFLoaderService(logger)
        self.cleaner = TextCleanerService()
        self.chunker = ChunkingServices()
        self.embedding = EmbeddingService()
        self.vector_store = VectorStoreService(logger)

    def build_document_rag(self,payload:dict):
        self.logger.info(f"Working on file on path -> {payload['file_path']}")
        
        try:
            raw_text = self.reader.load_pdf(payload['file_path'])

            self.logger.info("Raw text extracted from the document")
        
        except Exception as FileFormatError:
            self.logger.error(f"Error occurred while loading PDF: {payload['file_path']}")
            self.redis_conn.push_to_dlq(payload)
            raise FileFormatError(f"Error occurred while loading PDF: {payload['file_path']}")

        clean_text = self.cleaner.clean(raw_text)

        self.logger.info("Raw text converted into a clean format")

        chunks = self.chunker.chunk_text(clean_text)

        self.logger.info("Chunking performed on clean text")

        documents=[]

        for index,chunk in enumerate(chunks):
            document = {
                "chunk":chunk,
                "metadata":{
                    "chunk_id":index,
                    "user_id":payload['user_id'],
                    "session_id":payload['session_id'],
                    "file_name":payload["file_name"]
                }
            }

            documents.append(document)

        self.logger.info("Document prepared with metadata(user_id,current_session and filename)")

        embedded_documents = self.embedding.generate_encoding(documents)

        self.logger.info("Document embedded!")
        
        try:
            self.vector_store.store_documents(embedded_documents)
            return True
        except Exception as e:
            self.logger.warning(f"Error in storing thr Chunks in Vector DB")
            return False
        
    
        
    
       
        
        
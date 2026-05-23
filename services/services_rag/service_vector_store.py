import chromadb
import uuid
from fastapi import Request

request = Request

class VectorStoreService:
    def __init__(self,logger):
        self.logger = logger

        self.client = chromadb.PersistentClient(
            path="./chroma_db"
        )

        self.collection = self.client.get_or_create_collection(
            name="resume_collection"
        )

        

    def store_documents(self,documents):
            try: 
                for doc in documents:
                    vector_id = str(uuid.uuid4())

                    self.collection.add(
                        ids=[vector_id],
                        embeddings=[doc["embedding"]],
                        documents=[doc["chunk"]],
                        metadatas=[doc["metadata"]]

                    )
                    self.logger.info(
                        f"{len(documents)} vector stored"
                    )
            except Exception as VectorStoreError:
                #self.logger.exception(VectorStoreError)
                import traceback
                traceback.print_exc()
            
    def similarity_search(self,query_embedding,user_id:str ,session_id:str,top_k=5):
        try:
            result = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                where={
                    "$or":[
                        {  "user_id":user_id},
                        {"session_id":session_id}
                    ]
                }
            )
        except Exception as e:
            self.logger.error(f"Error in similarity search: {str(e)}")
            raise Exception("Failed to perform similarity search.")
        
        return result
    
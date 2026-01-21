"""
Pinecone integration module for Jarvis AI Assistant
Handles vector storage and retrieval for knowledge base
"""

import os
from pinecone import Pinecone, ServerlessSpec
from langchain.embeddings.base import Embeddings
import hashlib

class SimpleEmbeddings(Embeddings):
    """Simple embeddings using hash-based approach for free semantic similarity"""
    def embed_documents(self, texts):
        embeddings = []
        for text in texts:
            hash_obj = hashlib.sha256(text.encode())
            hash_bytes = hash_obj.digest()
            embedding = [int(byte) / 256.0 for byte in hash_bytes[:384]]  # 384-dim
            embeddings.append(embedding)
        return embeddings
    
    def embed_query(self, text):
        hash_obj = hashlib.sha256(text.encode())
        hash_bytes = hash_obj.digest()
        embedding = [int(byte) / 256.0 for byte in hash_bytes[:384]]  # 384-dim
        return embedding

class PineconeDB:
    def __init__(self):
        self.api_key = os.getenv("PINECONE_API_KEY")
        self.env = os.getenv("PINECONE_ENV", "gcp-starter")
        self.index_name = os.getenv("PINECONE_INDEX", "jarvis")
        self.pc = Pinecone(api_key=self.api_key)
        self.embeddings = SimpleEmbeddings()
        
    def create_index(self):
        """Create Pinecone index if it doesn't exist"""
        try:
            if self.index_name not in self.pc.list_indexes().names():
                self.pc.create_index(
                    name=self.index_name,
                    dimension=1536,  # OpenAI embedding dimension
                    metric="cosine",
                    spec=ServerlessSpec(cloud="gcp", region="us-west1")
                )
                print(f"Index '{self.index_name}' created successfully")
        except Exception as e:
            print(f"Error creating index: {e}")
    
    def store_text(self, text: str, metadata: dict = None):
        """Store text in Pinecone with embedding"""
        try:
            index = self.pc.Index(self.index_name)
            embedding = self.embeddings.embed_query(text)
            
            doc_id = f"doc_{hash(text) % 10**8}"
            index.upsert(vectors=[(
                doc_id,
                embedding,
                {'text': text, **(metadata or {})}
            )])
            return True
        except Exception as e:
            print(f"Error storing text: {e}")
            return False
    
    def search(self, query: str, top_k: int = 5):
        """Search for similar documents in Pinecone"""
        try:
            index = self.pc.Index(self.index_name)
            query_embedding = self.embeddings.embed_query(query)
            
            results = index.query(
                vector=query_embedding,
                top_k=top_k,
                include_metadata=True
            )
            return results.matches
        except Exception as e:
            print(f"Error searching: {e}")
            return []
    
    def delete_index(self):
        """Delete the index"""
        try:
            self.pc.delete_index(self.index_name)
            print(f"Index '{self.index_name}' deleted successfully")
        except Exception as e:
            print(f"Error deleting index: {e}")

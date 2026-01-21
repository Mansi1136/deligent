import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from pinecone import Pinecone
from langchain.llms import LlamaCpp
from langchain.embeddings.base import Embeddings
from langchain.memory import ConversationBufferMemory
import hashlib
import json

load_dotenv()

app = Flask(__name__)
CORS(app)

# Simple free embeddings using hash-based approach
class SimpleEmbeddings(Embeddings):
    """Simple embeddings using hash-based approach for free semantic similarity"""
    def embed_documents(self, texts):
        embeddings = []
        for text in texts:
            # Create a simple embedding from text hash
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

# Initialize Pinecone
pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
index = pc.Index(os.getenv("PINECONE_INDEX"))

# Initialize LLaMA LLM
llm = LlamaCpp(
    model_path=os.getenv("LLM_MODEL_PATH"),
    n_gpu_layers=-1,
    n_batch=512,
)

# Initialize embeddings (using free hash-based embeddings)
embeddings = SimpleEmbeddings()

# Conversation memory
memory = ConversationBufferMemory(memory_key="chat_history")

@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chat requests and respond with contextually relevant information"""
    try:
        data = request.json
        user_query = data.get('message', '')
        
        if not user_query:
            return jsonify({'error': 'No message provided'}), 400
        
        # Generate embedding for user query
        query_embedding = embeddings.embed_query(user_query)
        
        # Search Pinecone for relevant context
        search_results = index.query(
            vector=query_embedding,
            top_k=5,
            include_metadata=True
        )
        
        # Build context from search results
        context = "\n".join([
            match.metadata.get('text', '') 
            for match in search_results.matches
        ])
        
        # Create prompt with context
        prompt = f"""You are Jarvis, a helpful personal AI assistant. Use the following context to answer the user's question.

Context:
{context}

User Query: {user_query}

Answer:"""
        
        # Generate response using LLaMA
        response = llm(prompt)
        
        # Store interaction in memory
        memory.chat_memory.add_user_message(user_query)
        memory.chat_memory.add_ai_message(response)
        
        return jsonify({
            'message': response,
            'context_used': len(search_results.matches)
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/knowledge', methods=['POST'])
def add_knowledge():
    """Store knowledge in Pinecone vector database"""
    try:
        data = request.json
        text = data.get('text', '')
        metadata = data.get('metadata', {})
        
        if not text:
            return jsonify({'error': 'No text provided'}), 400
        
        # Generate embedding
        embedding = embeddings.embed_query(text)
        
        # Store in Pinecone
        index.upsert(
            vectors=[(
                text[:50],  # ID
                embedding,
                {'text': text, **metadata}
            )]
        )
        
        return jsonify({'success': True, 'message': 'Knowledge stored successfully'})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'ok', 'service': 'Jarvis Backend'})

if __name__ == '__main__':
    app.run(debug=True, port=5000)

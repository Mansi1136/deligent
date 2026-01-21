# Jarvis - Your Personal AI Assistant

A self-hosted personal AI assistant powered by LLaMA with Pinecone vector storage and a React chatbot UI.

## Project Structure

```
jarvis-assistant/
├── backend/
│   ├── app.py              # Flask backend with LLM and chat API
│   ├── pinecone_db.py      # Pinecone integration module
│   ├── requirements.txt    # Python dependencies
│   └── .env.example        # Environment variables template
└── frontend/
    ├── src/
    │   ├── ChatUI.js       # Chat interface component
    │   ├── ChatUI.css      # Styling for chat
    │   ├── App.js          # Main React app
    │   ├── App.css         # App styling
    │   ├── index.js        # React entry point
    │   └── index.css       # Global styles
    ├── public/
    │   └── index.html      # HTML template
    └── package.json        # Node dependencies
```

## Features

- **Self-Hosted LLM**: Integrated with LLaMA for local language model inference
- **Vector Database**: Pinecone integration for storing and retrieving knowledge
- **Chat API**: Flask backend with `/api/chat` and `/api/knowledge` endpoints
- **Modern UI**: React-based responsive chatbot interface
- **Context-Aware Responses**: Uses vector similarity search for relevant context

## Setup Instructions

### Backend Setup

1. **Install Python dependencies**:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env and add your Pinecone API key and OpenAI API key
   ```

3. **Download LLaMA Model**:
   ```bash
   mkdir -p models
   # Download LLaMA 7B GGUF model and place in models/ directory
   ```

4. **Start backend**:
   ```bash
   python app.py
   ```

### Frontend Setup

1. **Install Node dependencies**:
   ```bash
   cd frontend
   npm install
   ```

2. **Start development server**:
   ```bash
   npm start
   ```

The frontend will be available at `http://localhost:3000`

## API Endpoints

- **POST /api/chat**: Send message and get response
  ```json
  {
    "message": "What is artificial intelligence?"
  }
  ```

- **POST /api/knowledge**: Store knowledge in vector database
  ```json
  {
    "text": "Knowledge content here",
    "metadata": {"source": "document"}
  }
  ```

- **GET /api/health**: Health check endpoint

## Requirements

- Python 3.8+
- Node.js 14+
- Pinecone API key
- OpenAI API key (for embeddings)
- LLaMA model file (GGUF format)

## Environment Variables

Set these in `backend/.env`:
- `PINECONE_API_KEY`: Your Pinecone API key
- `PINECONE_ENV`: Pinecone environment
- `PINECONE_INDEX`: Index name (default: jarvis)
- `OPENAI_API_KEY`: OpenAI API key for embeddings
- `LLM_MODEL_PATH`: Path to LLaMA GGUF model
- `FLASK_ENV`: Environment (development/production)

## Usage

1. Start the backend Flask server
2. Start the frontend React app
3. Open `http://localhost:3000` in your browser
4. Type your queries and interact with Jarvis!

## Technologies Used

- **Backend**: Flask, LangChain, LLaMA-CPP, Pinecone
- **Frontend**: React, Axios, React Icons
- **Database**: Pinecone Vector Database
- **LLM**: LLaMA (Meta)

---

Built with ❤️ for the Code Meets Co-Pilot programming assignment
# deligent

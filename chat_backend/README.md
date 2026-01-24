# Graphiti Chat Backend

A FastAPI-based chat backend that uses Graphiti's temporal knowledge graph for conversational AI with memory.

## Features

- **Persistent Conversation Memory**: Stores all messages as episodes in Graphiti's knowledge graph
- **Context-Aware Responses**: Retrieves relevant conversation history using hybrid search
- **Session Management**: Maintains separate conversation threads per session
- **Real-time Graph Updates**: Incrementally updates the knowledge graph with each message
- **OpenAI Integration**: Generates responses using OpenAI's language models

## Setup

### Prerequisites

1. **Neo4j Database**: Install and run Neo4j locally or use Neo4j Desktop
   - Default connection: `bolt://localhost:7687`
   - Default credentials: `neo4j/password`

2. **Python 3.10+**: Ensure Python is installed

3. **OpenAI API Key**: Set in `.env` file (already configured in root)

### Installation

```bash
# Navigate to chat_backend directory
cd chat_backend

# Install dependencies
pip install -r requirements.txt

# Or use uv (if installed)
uv pip install -r requirements.txt
```

### Configuration

The backend reads configuration from the `.env` file in the repository root:

```env
OPENAI_API_KEY=your_openai_api_key_here
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=password
```

## Running the Server

```bash
# From the chat_backend directory
python main.py

# Or with uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The server will be available at:
- API: `http://localhost:8000`
- Health Check: `http://localhost:8000/api/health`
- API Docs: `http://localhost:8000/docs`

## API Endpoints

### POST /api/chat

Send a message and receive an AI response with conversation memory.

**Request:**
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "message": "What is Graphiti?"
}
```

**Response:**
```json
{
  "reply": "Graphiti is a temporal knowledge graph framework...",
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "sources": [
    "Graphiti is a framework for building temporally-aware knowledge graphs",
    "Graphiti supports incremental updates and efficient retrieval"
  ]
}
```

### GET /api/health

Check if the backend and Graphiti are properly initialized.

**Response:**
```json
{
  "status": "healthy",
  "graphiti_initialized": true,
  "timestamp": "2026-01-23T10:30:00.000000"
}
```

## How It Works

1. **Message Storage**: Each user and assistant message is stored as an episode in Graphiti with session-based grouping
2. **Context Retrieval**: Before responding, the system searches the knowledge graph for relevant facts from the conversation history
3. **Response Generation**: OpenAI generates a response using the retrieved context and current question
4. **Knowledge Graph Update**: The assistant's response is stored back into the graph, creating new entities and relationships

## Troubleshooting

### Neo4j Connection Issues

If you see connection errors:
- Ensure Neo4j is running (`neo4j status` or check Neo4j Desktop)
- Verify connection details in `.env` file
- Check Neo4j is accessible at `bolt://localhost:7687`

### OpenAI API Errors

- Verify `OPENAI_API_KEY` is set correctly in `.env`
- Check API quota and rate limits
- Review logs for specific error messages

## Logging

The backend uses structured logging to track:
- Session IDs (truncated for privacy)
- Message lengths
- Graphiti query timing
- LLM response latency
- Error details

Logs are output to stdout in the format:
```
2026-01-23 10:30:00 - chat_backend.main - INFO - Processing chat request | session=550e8400... | message_length=23
```

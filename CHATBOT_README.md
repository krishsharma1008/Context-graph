# Graphiti Chatbot - Quick Start Guide

A full-stack conversational AI application built on Graphiti's temporal knowledge graph framework.

## What is This?

This chatbot demonstrates Graphiti's ability to maintain conversational memory using a temporal knowledge graph. Unlike traditional chatbots that forget context or rely on simple conversation history, this chatbot:

- **Remembers everything** across conversation sessions
- **Builds a knowledge graph** of facts and relationships from your conversations
- **Retrieves relevant context** using hybrid semantic and graph-based search
- **Shows its work** by displaying the knowledge graph facts used to answer your questions

## Quick Start (5 Minutes)

### Prerequisites

- Python 3.10+
- Node.js 18+
- Neo4j (see setup below)

### 1. Start Neo4j

**Option A: Neo4j Desktop (Recommended)**
1. Download and install [Neo4j Desktop](https://neo4j.com/download/)
2. Create a new database
3. Start it (default credentials: `neo4j`/`password`)

**Option B: Docker**
```bash
docker run -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/password \
  neo4j:5.22.0
```

### 2. Verify Configuration

The `.env` file in the repository root has been pre-configured with:
- Your OpenAI API key
- Neo4j connection settings

If you need to change Neo4j credentials, edit `.env`:
```env
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_password
```

### 3. Start the Backend

```bash
cd chat_backend
pip install -r requirements.txt
python main.py
```

The backend will start at `http://localhost:8000`. You should see:
```
INFO: Graphiti initialized successfully
INFO: Uvicorn running on http://0.0.0.0:8000
```

### 4. Start the Frontend

Open a new terminal:
```bash
cd chat_frontend
npm install
npm run dev
```

The chat UI will open at `http://localhost:3000`.

### 5. Start Chatting!

Open `http://localhost:3000` in your browser. Try these example conversations:

**Example 1: Building Context**
```
You: My name is Alex and I work as a software engineer at TechCorp.
Bot: Nice to meet you, Alex! ...

You: I'm working on a Python project using FastAPI.
Bot: That sounds interesting! ...

You: What do you know about me?
Bot: Based on our conversation, you're Alex, a software engineer at TechCorp
     working on a Python project with FastAPI.
     
     📚 Context used:
     - Alex works as a software engineer
     - Alex is working on a Python project
     - The project uses FastAPI
```

**Example 2: Knowledge Graph Memory**
```
You: I have two dogs named Max and Luna.
Bot: How wonderful! ...

You: Max is 5 years old and Luna is 3.
Bot: Thanks for sharing! ...

[Close browser and reopen later]

You: How old are my dogs?
Bot: Based on what you told me earlier, Max is 5 years old and Luna is 3.
     
     📚 Context used:
     - You have a dog named Max
     - Max is 5 years old
     - You have a dog named Luna  
     - Luna is 3 years old
```

## Features

### Frontend
- ✨ Modern, gradient-themed UI
- 💬 Real-time message sending
- 📚 Context source display
- 🔄 Session persistence (survives page refresh)
- 📱 Responsive design (desktop and mobile)
- ⚡ Loading indicators
- ❌ Error handling with retry

### Backend
- 🧠 Graphiti temporal knowledge graph integration
- 🔍 Hybrid semantic + graph search for context
- 📝 Episode-based conversation storage
- 🤖 OpenAI GPT integration
- 📊 Structured logging
- 🧪 Comprehensive test coverage

## How It Works

```
User Message → Backend → [1] Store in Graphiti
                         [2] Search for relevant context
                         [3] Generate response with OpenAI
                         [4] Store response in Graphiti
                         [5] Return to user
```

### Knowledge Graph Example

After this conversation:
```
User: I live in San Francisco and I love hiking.
Bot: That's great! ...

User: My favorite trail is the Lands End trail.
Bot: Lands End is beautiful! ...
```

Graphiti creates this knowledge graph:
```
(User) -[LIVES_IN]-> (San Francisco)
(User) -[ENJOYS]-> (Hiking)
(User) -[FAVORITE_TRAIL]-> (Lands End trail)
(Lands End trail) -[LOCATED_IN]-> (San Francisco)
```

When you later ask "Where do I like to hike?", Graphiti:
1. Searches the graph for relevant facts
2. Finds the hiking and trail relationships
3. Retrieves context about San Francisco and Lands End
4. Generates a response using this context

## Project Structure

```
context graphs/
├── chat_backend/          # FastAPI backend
│   ├── main.py           # Main application
│   ├── test_chat_api.py  # Tests
│   └── README.md         # Detailed backend docs
├── chat_frontend/        # React frontend
│   ├── src/
│   │   ├── components/   # UI components
│   │   ├── api.js        # Backend client
│   │   └── App.jsx       # Main app
│   └── README.md         # Detailed frontend docs
├── .env                  # Configuration (SECRETS!)
└── dev_documentation.txt # Complete technical docs
```

## API Endpoints

### POST /api/chat
Send a message and get a response.

**Request:**
```json
{
  "session_id": "uuid-here",
  "message": "What is Graphiti?"
}
```

**Response:**
```json
{
  "reply": "Graphiti is a temporal knowledge graph framework...",
  "session_id": "uuid-here",
  "sources": ["Fact 1", "Fact 2"]
}
```

### GET /api/health
Check backend status.

**Response:**
```json
{
  "status": "healthy",
  "graphiti_initialized": true
}
```

## Testing

### Backend Tests
```bash
cd chat_backend
pytest test_chat_api.py -v
```

Coverage:
- ✅ Health check endpoint
- ✅ Chat endpoint validation
- ✅ Error handling
- ✅ Graphiti integration
- ✅ Concurrent requests

### Frontend Tests
```bash
cd chat_frontend
npm test
```

Coverage:
- ✅ Message rendering
- ✅ Input handling
- ✅ Loading states
- ✅ Error states
- ✅ User interactions

## Troubleshooting

### "Failed to connect to Neo4j"
- Verify Neo4j is running: Open `http://localhost:7474`
- Check credentials in `.env` file
- Test connection: `telnet localhost 7687`

### "OPENAI_API_KEY not set"
- Verify `.env` file exists in repository root
- Check the API key is valid
- Restart the backend after changing `.env`

### "Failed to send message" in UI
- Check backend is running: `curl http://localhost:8000/api/health`
- Check browser DevTools Console for errors
- Verify CORS is enabled on backend

### Messages don't preserve context
- Check Neo4j is running and accessible
- Verify episodes are being stored (Neo4j Browser: `MATCH (n) RETURN n`)
- Check backend logs for search errors

## Exploring the Knowledge Graph

1. Open Neo4j Browser at `http://localhost:7474`
2. Log in (default: `neo4j`/`password`)
3. Run queries:

**View all conversations:**
```cypher
MATCH (n:EpisodicNode) RETURN n LIMIT 25
```

**View all entities:**
```cypher
MATCH (n:EntityNode) RETURN n LIMIT 25
```

**View relationships:**
```cypher
MATCH (a)-[r]->(b) RETURN a, r, b LIMIT 25
```

**Find conversations for a session:**
```cypher
MATCH (n) WHERE n.group_id = "your-session-id" RETURN n
```

## Configuration

### Environment Variables

Edit `.env` in repository root:

```env
# OpenAI (Required)
OPENAI_API_KEY=sk-...

# Neo4j (Required)
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=password

# Optional
GRAPHITI_TELEMETRY_ENABLED=false
SEMAPHORE_LIMIT=10
```

### Backend Settings

Edit `chat_backend/main.py`:
- Port: Change `port=8000` in `uvicorn.run()`
- Context facts limit: Change `max_facts=5` in `retrieve_context()`
- CORS origins: Modify `allow_origins` in `CORSMiddleware`

### Frontend Settings

Edit `chat_frontend/vite.config.js`:
- Port: Change `port: 3000` in `server`
- Backend URL: Update `target` in `proxy`

## Performance Tuning

### Increase Concurrency
If you have higher OpenAI rate limits:
```env
SEMAPHORE_LIMIT=50  # Default is 10
```

### Adjust Context Retrieval
In `chat_backend/main.py`, change:
```python
context = await retrieve_context(
    session_id=request.session_id,
    query=request.message,
    max_facts=10  # Default is 5
)
```

## Security Notes

⚠️ **Important:** This is a development setup. For production:

- Add authentication (JWT, OAuth)
- Implement rate limiting
- Use HTTPS only
- Restrict CORS origins
- Add input sanitization
- Rotate API keys regularly
- Enable audit logging

## Advanced Usage

### Start Fresh Conversation
Click "New Chat" button in the UI, or:
```javascript
localStorage.removeItem('graphiti_session_id')
```

### Use Different OpenAI Model
Edit `.env`:
```env
# Add these (optional)
OPENAI_BASE_URL=https://api.openai.com/v1
MODEL_NAME=gpt-4
EMBEDDING_MODEL_NAME=text-embedding-3-small
```

### Export Conversation
Open Neo4j Browser and run:
```cypher
MATCH (n) WHERE n.group_id = "your-session-id"
RETURN n.episode_body
```

## Documentation

- **Backend Details**: See `chat_backend/README.md`
- **Frontend Details**: See `chat_frontend/README.md`
- **Technical Docs**: See `dev_documentation.txt`
- **Graphiti Docs**: https://help.getzep.com/graphiti

## Support

- **Graphiti Discord**: https://discord.com/invite/W8Kw6bsgXQ
- **GitHub Issues**: https://github.com/getzep/graphiti/issues
- **OpenAI Support**: https://help.openai.com

## What's Next?

Try these experiments:

1. **Multi-turn reasoning**: Have a conversation where you build up context across many turns
2. **Temporal queries**: Ask "What did I tell you yesterday?"
3. **Relationship discovery**: Tell it about people and places, then ask about connections
4. **Context visualization**: Explore the knowledge graph in Neo4j Browser
5. **Performance testing**: See how it handles long conversations

Enjoy exploring Graphiti's conversational memory! 🚀

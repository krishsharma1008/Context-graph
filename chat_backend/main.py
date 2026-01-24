"""
Chat Backend for Graphiti Knowledge Graph Chatbot

This module provides a FastAPI-based chat backend that:
- Uses Graphiti to store conversational episodes in a temporal knowledge graph
- Retrieves relevant context using hybrid search (semantic + graph traversal)
- Generates responses using OpenAI while maintaining conversation history
"""

import json
import logging
import os
import time
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Any, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from graphiti_core import Graphiti
from graphiti_core.prompts.models import Message
from pydantic import BaseModel, Field

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# Pydantic models for request/response
class ChatRequest(BaseModel):
    """Request model for chat endpoint"""
    session_id: str = Field(..., description="Unique session identifier for conversation continuity")
    message: str = Field(..., min_length=1, description="User's message text")


class ChatResponse(BaseModel):
    """Response model for chat endpoint"""
    reply: str = Field(..., description="Assistant's reply")
    session_id: str = Field(..., description="Session identifier")
    sources: Optional[list[str]] = Field(default=None, description="Retrieved context snippets used to generate the reply")


# Global Graphiti instance
graphiti_client: Optional[Graphiti] = None


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Lifecycle manager for FastAPI app - initializes Graphiti on startup"""
    global graphiti_client
    
    # Load environment variables
    openai_api_key = os.getenv('OPENAI_API_KEY')
    neo4j_uri = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
    neo4j_user = os.getenv('NEO4J_USER', 'neo4j')
    neo4j_password = os.getenv('NEO4J_PASSWORD', 'password')
    
    if not openai_api_key:
        logger.error("OPENAI_API_KEY environment variable not set")
        raise ValueError("OPENAI_API_KEY is required")
    
    logger.info(f"Initializing Graphiti with Neo4j at {neo4j_uri}")
    
    try:
        # Initialize Graphiti client
        graphiti_client = Graphiti(
            uri=neo4j_uri,
            user=neo4j_user,
            password=neo4j_password,
        )
        
        # Build necessary indices and constraints
        await graphiti_client.build_indices_and_constraints()
        logger.info("Graphiti initialized successfully")
        
        yield
        
    except Exception as e:
        logger.error(f"Failed to initialize Graphiti: {e}")
        raise
    finally:
        # Cleanup on shutdown
        if graphiti_client:
            await graphiti_client.close()
            logger.info("Graphiti client closed")


# Initialize FastAPI app
app = FastAPI(
    title="Graphiti Chat Backend",
    description="A conversational AI backend powered by Graphiti knowledge graphs",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware to allow React frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


async def store_episode(session_id: str, role: str, content: str) -> None:
    """Store a chat message as an episode in Graphiti"""
    if not graphiti_client:
        raise RuntimeError("Graphiti client not initialized")
    
    timestamp = datetime.now()
    episode_text = f"[{role}]: {content}"
    
    try:
        logger.info(f"Storing episode for session {session_id[:8]}... | role={role} | length={len(content)}")
        
        await graphiti_client.add_episode(
            name=f"{role}_message_{timestamp.isoformat()}",
            episode_body=episode_text,
            source_description=f"Chat message from {role}",
            reference_time=timestamp,
            group_id=session_id,
        )
        
        logger.info(f"Episode stored successfully for session {session_id[:8]}...")
        
    except Exception as e:
        logger.error(f"Failed to store episode: {e}")
        raise


async def retrieve_context(session_id: str, query: str, max_facts: int = 5) -> list[str]:
    """Retrieve relevant context from Graphiti using hybrid search"""
    if not graphiti_client:
        raise RuntimeError("Graphiti client not initialized")
    
    try:
        start_time = time.time()
        logger.info(f"Retrieving context for session {session_id[:8]}... | query length={len(query)}")
        
        # Search for relevant edges (facts/relationships) in the graph
        search_results = await graphiti_client.search(
            query=query,
            group_ids=[session_id],
            num_results=max_facts,
        )
        
        elapsed = time.time() - start_time
        logger.info(f"Context retrieval completed in {elapsed:.2f}s | found {len(search_results.edges)} edges")
        
        # Extract facts from edges
        context_snippets = []
        for edge in search_results.edges:
            if hasattr(edge, 'fact') and edge.fact:
                context_snippets.append(edge.fact)
        
        return context_snippets
        
    except Exception as e:
        logger.error(f"Failed to retrieve context: {e}")
        # Don't fail the request if context retrieval fails
        return []


def _extract_answer_from_llm_response(response_dict: dict[str, Any]) -> str:
    """
    Extract the answer text from LLM response dict.
    
    Tries to get 'answer' field first, then falls back to first string value,
    or stringifies the dict if no suitable field is found.
    """
    logger.debug(f"LLM response keys: {list(response_dict.keys())}")
    
    # Preferred: look for 'answer' field
    if 'answer' in response_dict and isinstance(response_dict['answer'], str):
        return response_dict['answer']
    
    # Fallback: look for any string field
    for value in response_dict.values():
        if isinstance(value, str) and value.strip():
            logger.warning(f"'answer' field not found, using first string field as fallback")
            return value
    
    # Last resort: stringify the entire response
    logger.warning(f"No suitable string field found in LLM response, stringifying entire dict")
    return json.dumps(response_dict)


async def generate_response(user_message: str, context: list[str]) -> str:
    """Generate a response using OpenAI with retrieved context"""
    if not graphiti_client:
        raise RuntimeError("Graphiti client not initialized")
    
    # Build the prompt with context
    context_text = "\n".join([f"- {fact}" for fact in context]) if context else "No previous context available."
    
    prompt = f"""You are a helpful AI assistant with access to a knowledge graph of our conversation history.

Relevant context from our conversation:
{context_text}

User's current question: {user_message}

Please provide a helpful, accurate response based on the context and the question. If the context doesn't contain relevant information, answer based on your general knowledge.

Respond with a JSON object in the format: {{"answer": "your response here"}}"""
    
    try:
        start_time = time.time()
        logger.info(f"Generating response | context facts={len(context)}")
        
        # Use Graphiti's LLM client with proper Message objects
        messages = [
            Message(role="system", content="You are a helpful AI assistant."),
            Message(role="user", content=prompt)
        ]
        
        # LLM client returns a dict (JSON object)
        response_dict = await graphiti_client.llm_client.generate_response(messages)
        
        elapsed = time.time() - start_time
        
        # Extract the answer from the response dict
        if not isinstance(response_dict, dict):
            logger.error(f"LLM response is not a dict: {type(response_dict)}")
            raise ValueError(f"Expected dict response from LLM, got {type(response_dict)}")
        
        answer = _extract_answer_from_llm_response(response_dict)
        
        logger.info(f"Response generated in {elapsed:.2f}s | length={len(answer)}")
        
        return answer
        
    except Exception as e:
        logger.error(f"Failed to generate response: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate response: {str(e)}"
        )


@app.get('/api/health')
async def health_check():
    """Health check endpoint"""
    is_healthy = graphiti_client is not None
    return JSONResponse(
        content={
            'status': 'healthy' if is_healthy else 'unhealthy',
            'graphiti_initialized': is_healthy,
            'timestamp': datetime.now().isoformat()
        },
        status_code=200 if is_healthy else 503
    )


@app.post('/api/chat', response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    """
    Main chat endpoint - handles user messages and returns AI responses.
    
    Process:
    1. Store user message as an episode in Graphiti
    2. Retrieve relevant context from conversation history
    3. Generate response using OpenAI with context
    4. Store assistant response as an episode
    5. Return response to user
    """
    if not graphiti_client:
        raise HTTPException(
            status_code=503,
            detail="Graphiti client not initialized"
        )
    
    try:
        logger.info(f"Processing chat request | session={request.session_id[:8]}... | message_length={len(request.message)}")
        
        # Step 1: Store user message
        await store_episode(
            session_id=request.session_id,
            role="user",
            content=request.message
        )
        
        # Step 2: Retrieve relevant context
        context = await retrieve_context(
            session_id=request.session_id,
            query=request.message,
            max_facts=5
        )
        
        # Step 3: Generate response
        assistant_reply = await generate_response(
            user_message=request.message,
            context=context
        )
        
        # Step 4: Store assistant response
        await store_episode(
            session_id=request.session_id,
            role="assistant",
            content=assistant_reply
        )
        
        logger.info(f"Chat request completed successfully | session={request.session_id[:8]}...")
        
        # Step 5: Return response
        return ChatResponse(
            reply=assistant_reply,
            session_id=request.session_id,
            sources=context if context else None
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in chat endpoint: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    
    # Run the server
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

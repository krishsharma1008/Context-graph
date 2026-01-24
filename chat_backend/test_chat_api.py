"""
Unit and integration tests for the chat backend API

Tests cover:
- Health check endpoint
- Chat endpoint with valid input
- Error handling for missing/invalid input
- Graphiti integration mocking
"""

import os
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi.testclient import TestClient


# Set test environment variables before importing main
os.environ['OPENAI_API_KEY'] = 'test-key'
os.environ['NEO4J_URI'] = 'bolt://localhost:7687'
os.environ['NEO4J_USER'] = 'neo4j'
os.environ['NEO4J_PASSWORD'] = 'test'


@pytest.fixture
def mock_graphiti():
    """Mock Graphiti client for testing"""
    mock = MagicMock()
    mock.add_episode = AsyncMock()
    mock.search = AsyncMock()
    mock.llm_client = MagicMock()
    # LLM client now returns a dict with "answer" field
    mock.llm_client.generate_response = AsyncMock(return_value={"answer": "This is a test response"})
    mock.build_indices_and_constraints = AsyncMock()
    mock.close = AsyncMock()
    
    # Mock search results
    mock_edge = MagicMock()
    mock_edge.fact = "Test fact from conversation"
    
    mock_search_result = MagicMock()
    mock_search_result.edges = [mock_edge]
    mock.search.return_value = mock_search_result
    
    return mock


@pytest.fixture
def client(mock_graphiti):
    """FastAPI test client with mocked Graphiti"""
    with patch('main.Graphiti', return_value=mock_graphiti):
        # Import after patching
        from main import app
        
        # Override lifespan to use mock
        with patch('main.graphiti_client', mock_graphiti):
            with TestClient(app) as test_client:
                yield test_client


def test_health_check(client):
    """Test health check endpoint returns 200 OK"""
    response = client.get('/api/health')
    
    assert response.status_code == 200
    data = response.json()
    assert data['status'] in ['healthy', 'unhealthy']
    assert 'graphiti_initialized' in data
    assert 'timestamp' in data


def test_chat_valid_request(client, mock_graphiti):
    """Test chat endpoint with valid request"""
    request_data = {
        'session_id': 'test-session-123',
        'message': 'Hello, how are you?'
    }
    
    response = client.post('/api/chat', json=request_data)
    
    assert response.status_code == 200
    data = response.json()
    
    # Check response structure
    assert 'reply' in data
    assert 'session_id' in data
    assert data['session_id'] == 'test-session-123'
    assert isinstance(data['reply'], str)
    assert len(data['reply']) > 0
    
    # Verify Graphiti methods were called
    assert mock_graphiti.add_episode.call_count == 2  # user + assistant messages
    assert mock_graphiti.search.call_count == 1


def test_chat_empty_message(client):
    """Test chat endpoint rejects empty message"""
    request_data = {
        'session_id': 'test-session-123',
        'message': ''
    }
    
    response = client.post('/api/chat', json=request_data)
    
    # Should return validation error
    assert response.status_code == 422


def test_chat_missing_session_id(client):
    """Test chat endpoint requires session_id"""
    request_data = {
        'message': 'Hello'
    }
    
    response = client.post('/api/chat', json=request_data)
    
    # Should return validation error
    assert response.status_code == 422


def test_chat_invalid_json(client):
    """Test chat endpoint with invalid JSON"""
    response = client.post(
        '/api/chat',
        data='invalid json',
        headers={'Content-Type': 'application/json'}
    )
    
    assert response.status_code == 422


def test_chat_with_context(client, mock_graphiti):
    """Test that chat endpoint uses retrieved context"""
    request_data = {
        'session_id': 'test-session-456',
        'message': 'What did we talk about?'
    }
    
    response = client.post('/api/chat', json=request_data)
    
    assert response.status_code == 200
    data = response.json()
    
    # Should include sources if context was retrieved
    if data.get('sources'):
        assert isinstance(data['sources'], list)
        assert len(data['sources']) > 0
    
    # Verify search was called with correct parameters
    mock_graphiti.search.assert_called_once()
    call_args = mock_graphiti.search.call_args
    assert call_args.kwargs['group_ids'] == ['test-session-456']


@pytest.mark.asyncio
async def test_store_episode_error_handling(mock_graphiti):
    """Test error handling when storing episode fails"""
    mock_graphiti.add_episode.side_effect = Exception("Database connection failed")
    
    with patch('main.Graphiti', return_value=mock_graphiti):
        from main import store_episode
        
        with pytest.raises(Exception) as exc_info:
            await store_episode('test-session', 'user', 'test message')
        
        assert "Database connection failed" in str(exc_info.value)


@pytest.mark.asyncio
async def test_retrieve_context_error_handling(mock_graphiti):
    """Test that context retrieval errors don't crash the app"""
    mock_graphiti.search.side_effect = Exception("Search failed")
    
    with patch('main.Graphiti', return_value=mock_graphiti):
        with patch('main.graphiti_client', mock_graphiti):
            from main import retrieve_context
            
            # Should return empty list on error, not raise
            result = await retrieve_context('test-session', 'test query')
            assert result == []


def test_chat_concurrent_requests(client, mock_graphiti):
    """Test handling multiple concurrent chat requests"""
    import concurrent.futures
    
    def send_request(session_id):
        return client.post('/api/chat', json={
            'session_id': session_id,
            'message': 'Test message'
        })
    
    # Send multiple requests concurrently
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        futures = [
            executor.submit(send_request, f'session-{i}')
            for i in range(3)
        ]
        responses = [f.result() for f in futures]
    
    # All should succeed
    for response in responses:
        assert response.status_code == 200
        assert 'reply' in response.json()


def test_chat_llm_response_without_answer_field(client, mock_graphiti):
    """Test chat endpoint handles LLM responses without 'answer' field"""
    # Mock LLM to return dict with different field name
    mock_graphiti.llm_client.generate_response = AsyncMock(
        return_value={"text": "Response without answer field"}
    )
    
    request_data = {
        'session_id': 'test-session-789',
        'message': 'Test message'
    }
    
    response = client.post('/api/chat', json=request_data)
    
    assert response.status_code == 200
    data = response.json()
    
    # Should use first string field as fallback
    assert 'reply' in data
    assert data['reply'] == "Response without answer field"


def test_chat_llm_response_malformed(client, mock_graphiti):
    """Test chat endpoint handles malformed LLM responses"""
    # Mock LLM to return dict with no string fields
    mock_graphiti.llm_client.generate_response = AsyncMock(
        return_value={"count": 42, "data": [1, 2, 3]}
    )
    
    request_data = {
        'session_id': 'test-session-999',
        'message': 'Test message'
    }
    
    response = client.post('/api/chat', json=request_data)
    
    assert response.status_code == 200
    data = response.json()
    
    # Should return stringified JSON as last resort
    assert 'reply' in data
    assert isinstance(data['reply'], str)
    # The reply should contain the JSON representation
    assert 'count' in data['reply'] or '42' in data['reply']


@pytest.mark.asyncio
async def test_extract_answer_from_llm_response():
    """Test the answer extraction helper function"""
    from main import _extract_answer_from_llm_response
    
    # Test with proper 'answer' field
    result = _extract_answer_from_llm_response({"answer": "Test answer"})
    assert result == "Test answer"
    
    # Test with alternative string field
    result = _extract_answer_from_llm_response({"response": "Alternative field"})
    assert result == "Alternative field"
    
    # Test with no string fields (should stringify)
    result = _extract_answer_from_llm_response({"count": 10})
    assert "count" in result or "10" in result


if __name__ == '__main__':
    pytest.main([__file__, '-v'])

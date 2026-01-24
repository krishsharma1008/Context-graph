/**
 * API client for communicating with Graphiti chat backend
 */

const API_BASE_URL = 'http://localhost:8000'

/**
 * Send a chat message to the backend
 * @param {string} sessionId - Unique session identifier
 * @param {string} message - User's message text
 * @returns {Promise<{reply: string, session_id: string, sources?: string[]}>}
 */
export async function sendMessage(sessionId, message) {
  const response = await fetch(`${API_BASE_URL}/api/chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      session_id: sessionId,
      message: message,
    }),
  })

  if (!response.ok) {
    const error = await response.json().catch(() => ({}))
    throw new Error(error.detail || `HTTP ${response.status}: ${response.statusText}`)
  }

  return response.json()
}

/**
 * Check backend health status
 * @returns {Promise<{status: string, graphiti_initialized: boolean}>}
 */
export async function checkHealth() {
  const response = await fetch(`${API_BASE_URL}/api/health`)
  
  if (!response.ok) {
    throw new Error(`Health check failed: ${response.statusText}`)
  }

  return response.json()
}

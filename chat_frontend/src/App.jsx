import { useState, useEffect } from 'react'
import ChatWindow from './components/ChatWindow'
import MessageInput from './components/MessageInput'
import { sendMessage } from './api'
import './App.css'

function generateSessionId() {
  return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
    const r = Math.random() * 16 | 0
    const v = c === 'x' ? r : (r & 0x3 | 0x8)
    return v.toString(16)
  })
}

function App() {
  const [sessionId, setSessionId] = useState('')
  const [messages, setMessages] = useState([])
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState(null)

  // Initialize session ID on mount
  useEffect(() => {
    const storedSessionId = localStorage.getItem('graphiti_session_id')
    if (storedSessionId) {
      setSessionId(storedSessionId)
    } else {
      const newSessionId = generateSessionId()
      localStorage.setItem('graphiti_session_id', newSessionId)
      setSessionId(newSessionId)
    }
  }, [])

  const handleSendMessage = async (text) => {
    if (!text.trim() || isLoading) return

    const userMessage = {
      id: Date.now(),
      role: 'user',
      content: text,
      timestamp: new Date()
    }

    setMessages(prev => [...prev, userMessage])
    setIsLoading(true)
    setError(null)

    try {
      const response = await sendMessage(sessionId, text)
      
      const assistantMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        content: response.reply,
        timestamp: new Date(),
        sources: response.sources
      }

      setMessages(prev => [...prev, assistantMessage])
    } catch (err) {
      console.error('Error sending message:', err)
      setError(err.message || 'Failed to send message. Please try again.')
      
      // Remove the user message on error
      setMessages(prev => prev.filter(msg => msg.id !== userMessage.id))
    } finally {
      setIsLoading(false)
    }
  }

  const handleClearChat = () => {
    setMessages([])
    const newSessionId = generateSessionId()
    localStorage.setItem('graphiti_session_id', newSessionId)
    setSessionId(newSessionId)
    setError(null)
  }

  return (
    <div className="app-container">
      <div className="chat-container">
        <div className="chat-header">
          <div className="header-content">
            <div className="header-title">
              <h1>Premium Auto Group</h1>
              <p className="header-subtitle">Your Intelligent Automotive Assistant</p>
            </div>
            <button 
              className="clear-button"
              onClick={handleClearChat}
              title="Start new conversation"
            >
              New Chat
            </button>
          </div>
        </div>

        {error && (
          <div className="error-banner">
            <span className="error-icon">⚠️</span>
            <span>{error}</span>
            <button 
              className="error-close"
              onClick={() => setError(null)}
            >
              ×
            </button>
          </div>
        )}

        <ChatWindow 
          messages={messages} 
          isLoading={isLoading}
        />

        <MessageInput 
          onSendMessage={handleSendMessage}
          disabled={isLoading}
        />
      </div>
    </div>
  )
}

export default App

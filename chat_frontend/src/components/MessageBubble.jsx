import './MessageBubble.css'

function MessageBubble({ role, content, timestamp, sources }) {
  const formatTime = (date) => {
    return new Date(date).toLocaleTimeString('en-US', {
      hour: 'numeric',
      minute: '2-digit',
      hour12: true
    })
  }

  return (
    <div className={`message-bubble ${role}`}>
      <div className="message-content">
        <div className="message-text">{content}</div>
        
        {sources && sources.length > 0 && (
          <div className="message-sources">
            <div className="sources-header">📚 Context used:</div>
            <ul>
              {sources.map((source, index) => (
                <li key={index}>{source}</li>
              ))}
            </ul>
          </div>
        )}
        
        <div className="message-timestamp">
          {formatTime(timestamp)}
        </div>
      </div>
    </div>
  )
}

export default MessageBubble

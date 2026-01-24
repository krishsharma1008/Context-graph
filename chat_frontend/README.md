# Graphiti Chat Frontend

A modern, responsive React-based chat interface for the Graphiti knowledge graph chatbot.

## Features

- **Modern UI**: Clean, gradient-themed interface with smooth animations
- **Real-time Chat**: Instant message sending and receiving
- **Session Persistence**: Conversations persist across page reloads
- **Context Display**: Shows retrieved knowledge graph facts used for responses
- **Responsive Design**: Works seamlessly on desktop and mobile devices
- **Loading States**: Visual feedback during message processing
- **Error Handling**: Graceful error display with retry options

## Prerequisites

- Node.js 18+ or npm/yarn
- Running Graphiti chat backend at `http://localhost:8000`

## Installation

```bash
# Navigate to frontend directory
cd chat_frontend

# Install dependencies
npm install

# Or with yarn
yarn install
```

## Running the App

```bash
# Development server with hot reload
npm run dev

# Or with yarn
yarn dev
```

The app will be available at `http://localhost:3000`

## Building for Production

```bash
# Create optimized production build
npm run build

# Preview production build
npm run preview
```

## Project Structure

```
chat_frontend/
├── src/
│   ├── components/
│   │   ├── ChatWindow.jsx        # Main chat message display
│   │   ├── ChatWindow.css
│   │   ├── MessageBubble.jsx     # Individual message component
│   │   ├── MessageBubble.css
│   │   ├── MessageInput.jsx      # Message input field
│   │   └── MessageInput.css
│   ├── api.js                    # Backend API client
│   ├── App.jsx                   # Main app component
│   ├── App.css
│   ├── main.jsx                  # React entry point
│   └── index.css                 # Global styles
├── index.html
├── vite.config.js
└── package.json
```

## Key Components

### App.jsx
- Manages global state (session ID, messages, loading)
- Orchestrates communication between components and backend
- Handles session management and local storage

### ChatWindow.jsx
- Displays message history
- Auto-scrolls to newest messages
- Shows loading indicators
- Provides empty state for new conversations

### MessageBubble.jsx
- Renders individual messages with appropriate styling
- Differentiates between user and assistant messages
- Displays context sources when available
- Shows timestamps

### MessageInput.jsx
- Text input with multi-line support
- Submit on Enter, new line on Shift+Enter
- Disabled state during message processing
- Visual feedback for send action

## API Integration

The frontend communicates with the backend via REST API:

- **POST /api/chat**: Send message and receive response
- **GET /api/health**: Check backend status

See `src/api.js` for implementation details.

## Customization

### Colors

Edit the gradient colors in:
- `src/index.css` (background gradient)
- `src/App.css` (header gradient)
- Component CSS files (button and bubble gradients)

### Layout

Modify container dimensions in:
- `src/App.css` (.app-container max-width, height)

### Behavior

Adjust settings in `src/App.jsx`:
- Session ID generation
- Error retry logic
- Message display limit

## Troubleshooting

### Backend Connection Issues

If you see "Failed to send message" errors:
1. Verify the backend is running at `http://localhost:8000`
2. Check CORS is enabled on the backend
3. Open browser DevTools Network tab to inspect requests
4. Test the backend directly: `curl http://localhost:8000/api/health`

### Port Conflicts

If port 3000 is in use, edit `vite.config.js`:
```js
server: {
  port: 3001, // Change to available port
  // ...
}
```

### Build Issues

Clear caches and reinstall:
```bash
rm -rf node_modules package-lock.json
npm install
```

## Browser Support

- Chrome/Edge 90+
- Firefox 88+
- Safari 14+
- Mobile browsers (iOS Safari, Chrome Android)

## Performance

- Lazy loading for images and components
- Optimized re-renders with React best practices
- Virtual scrolling for large message histories (can be added if needed)
- Efficient state management

import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import MessageBubble from '../MessageBubble'

describe('MessageBubble', () => {
  it('renders user message correctly', () => {
    const message = {
      role: 'user',
      content: 'Hello, world!',
      timestamp: new Date('2026-01-23T10:30:00'),
    }

    render(
      <MessageBubble
        role={message.role}
        content={message.content}
        timestamp={message.timestamp}
      />
    )

    expect(screen.getByText('Hello, world!')).toBeInTheDocument()
  })

  it('renders assistant message correctly', () => {
    const message = {
      role: 'assistant',
      content: 'Hi there!',
      timestamp: new Date('2026-01-23T10:31:00'),
    }

    render(
      <MessageBubble
        role={message.role}
        content={message.content}
        timestamp={message.timestamp}
      />
    )

    expect(screen.getByText('Hi there!')).toBeInTheDocument()
  })

  it('displays sources when provided', () => {
    const sources = ['Fact 1', 'Fact 2']

    render(
      <MessageBubble
        role="assistant"
        content="Here's the answer"
        timestamp={new Date()}
        sources={sources}
      />
    )

    expect(screen.getByText('📚 Context used:')).toBeInTheDocument()
    expect(screen.getByText('Fact 1')).toBeInTheDocument()
    expect(screen.getByText('Fact 2')).toBeInTheDocument()
  })

  it('does not display sources section when empty', () => {
    render(
      <MessageBubble
        role="assistant"
        content="Simple message"
        timestamp={new Date()}
      />
    )

    expect(screen.queryByText('📚 Context used:')).not.toBeInTheDocument()
  })

  it('applies correct CSS class for user role', () => {
    const { container } = render(
      <MessageBubble
        role="user"
        content="Test"
        timestamp={new Date()}
      />
    )

    expect(container.querySelector('.message-bubble.user')).toBeInTheDocument()
  })

  it('applies correct CSS class for assistant role', () => {
    const { container } = render(
      <MessageBubble
        role="assistant"
        content="Test"
        timestamp={new Date()}
      />
    )

    expect(container.querySelector('.message-bubble.assistant')).toBeInTheDocument()
  })
})

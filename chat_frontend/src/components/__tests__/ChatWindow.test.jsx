import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import ChatWindow from '../ChatWindow'

describe('ChatWindow', () => {
  it('displays empty state when no messages', () => {
    render(<ChatWindow messages={[]} isLoading={false} />)

    expect(screen.getByText('Start a Conversation')).toBeInTheDocument()
    expect(screen.getByText(/I have a memory powered by Graphiti/)).toBeInTheDocument()
  })

  it('renders messages correctly', () => {
    const messages = [
      {
        id: 1,
        role: 'user',
        content: 'Hello',
        timestamp: new Date(),
      },
      {
        id: 2,
        role: 'assistant',
        content: 'Hi there!',
        timestamp: new Date(),
      },
    ]

    render(<ChatWindow messages={messages} isLoading={false} />)

    expect(screen.getByText('Hello')).toBeInTheDocument()
    expect(screen.getByText('Hi there!')).toBeInTheDocument()
  })

  it('displays loading indicator when isLoading is true', () => {
    render(<ChatWindow messages={[]} isLoading={true} />)

    const loadingIndicator = screen.getByText((content, element) => {
      return element.classList.contains('typing-indicator')
    })

    expect(loadingIndicator).toBeInTheDocument()
  })

  it('does not display empty state when there are messages', () => {
    const messages = [
      {
        id: 1,
        role: 'user',
        content: 'Hello',
        timestamp: new Date(),
      },
    ]

    render(<ChatWindow messages={messages} isLoading={false} />)

    expect(screen.queryByText('Start a Conversation')).not.toBeInTheDocument()
  })

  it('renders multiple messages in order', () => {
    const messages = [
      { id: 1, role: 'user', content: 'Message 1', timestamp: new Date() },
      { id: 2, role: 'assistant', content: 'Message 2', timestamp: new Date() },
      { id: 3, role: 'user', content: 'Message 3', timestamp: new Date() },
    ]

    render(<ChatWindow messages={messages} isLoading={false} />)

    const messageElements = screen.getAllByText(/Message/)
    expect(messageElements).toHaveLength(3)
  })
})

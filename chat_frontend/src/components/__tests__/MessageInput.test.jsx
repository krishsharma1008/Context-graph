import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import MessageInput from '../MessageInput'

describe('MessageInput', () => {
  it('renders input field and send button', () => {
    render(<MessageInput onSendMessage={vi.fn()} disabled={false} />)

    expect(screen.getByPlaceholderText(/Type your message/)).toBeInTheDocument()
    expect(screen.getByRole('button')).toBeInTheDocument()
  })

  it('calls onSendMessage when form is submitted', () => {
    const onSendMessage = vi.fn()
    render(<MessageInput onSendMessage={onSendMessage} disabled={false} />)

    const input = screen.getByPlaceholderText(/Type your message/)
    const form = input.closest('form')

    fireEvent.change(input, { target: { value: 'Test message' } })
    fireEvent.submit(form)

    expect(onSendMessage).toHaveBeenCalledWith('Test message')
  })

  it('clears input after sending message', () => {
    const onSendMessage = vi.fn()
    render(<MessageInput onSendMessage={onSendMessage} disabled={false} />)

    const input = screen.getByPlaceholderText(/Type your message/)
    const form = input.closest('form')

    fireEvent.change(input, { target: { value: 'Test message' } })
    fireEvent.submit(form)

    expect(input.value).toBe('')
  })

  it('does not send empty messages', () => {
    const onSendMessage = vi.fn()
    render(<MessageInput onSendMessage={onSendMessage} disabled={false} />)

    const input = screen.getByPlaceholderText(/Type your message/)
    const form = input.closest('form')

    fireEvent.change(input, { target: { value: '   ' } })
    fireEvent.submit(form)

    expect(onSendMessage).not.toHaveBeenCalled()
  })

  it('disables input when disabled prop is true', () => {
    render(<MessageInput onSendMessage={vi.fn()} disabled={true} />)

    const input = screen.getByPlaceholderText(/Type your message/)
    const button = screen.getByRole('button')

    expect(input).toBeDisabled()
    expect(button).toBeDisabled()
  })

  it('sends message on Enter key press', () => {
    const onSendMessage = vi.fn()
    render(<MessageInput onSendMessage={onSendMessage} disabled={false} />)

    const input = screen.getByPlaceholderText(/Type your message/)

    fireEvent.change(input, { target: { value: 'Test message' } })
    fireEvent.keyDown(input, { key: 'Enter', shiftKey: false })

    expect(onSendMessage).toHaveBeenCalledWith('Test message')
  })

  it('does not send message on Shift+Enter', () => {
    const onSendMessage = vi.fn()
    render(<MessageInput onSendMessage={onSendMessage} disabled={false} />)

    const input = screen.getByPlaceholderText(/Type your message/)

    fireEvent.change(input, { target: { value: 'Test message' } })
    fireEvent.keyDown(input, { key: 'Enter', shiftKey: true })

    expect(onSendMessage).not.toHaveBeenCalled()
  })
})

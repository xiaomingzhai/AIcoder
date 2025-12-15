'use client'

import { useState, useRef, useEffect } from 'react'
import { useQuery } from 'react-query'
import { api } from '@/lib/api'
import toast from 'react-hot-toast'

interface ChatbotPanelProps {
  projectId: string
  context?: {
    page?: string
    item_id?: string
    agent_id?: string
  }
}

interface Message {
  role: 'user' | 'assistant'
  content: string
  suggestions?: Array<{ type: string; action: string; data: any }>
}

export function ChatbotPanel({ projectId, context }: ChatbotPanelProps) {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const handleSend = async () => {
    if (!input.trim() || isLoading) return

    const userMessage: Message = { role: 'user', content: input }
    setMessages([...messages, userMessage])
    setInput('')
    setIsLoading(true)

    try {
      const response = await api.post(`/chatbot/${projectId}/chat`, {
        message: input,
        context: context || {},
      })

      const assistantMessage: Message = {
        role: 'assistant',
        content: response.data.response,
        suggestions: response.data.suggestions || [],
      }
      setMessages([...messages, userMessage, assistantMessage])
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to get response')
      setMessages([...messages, userMessage])
    } finally {
      setIsLoading(false)
    }
  }

  const handleSuggestion = (suggestion: { type: string; action: string; data: any }) => {
    setInput(suggestion.action)
  }

  const contextualPrompts = [
    { label: 'Refine coding scheme', prompt: 'How can I improve my coding scheme for better reliability?' },
    { label: 'Debug agent prompt', prompt: 'Help me debug my agent prompt template' },
    { label: 'Explain discrepancy', prompt: 'Explain the disagreement between coders' },
  ]

  return (
    <div className="flex flex-col h-full bg-white border border-gray-200 rounded-lg shadow-sm">
      <div className="p-4 border-b border-gray-200 bg-blue-50">
        <h3 className="font-semibold text-blue-900">AI Assistant</h3>
        <p className="text-xs text-blue-700 mt-1">Get help with your coding project</p>
      </div>

      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.length === 0 && (
          <div className="space-y-2">
            <p className="text-sm text-gray-600">Ask me anything about your project!</p>
            <div className="space-y-1">
              {contextualPrompts.map((prompt, idx) => (
                <button
                  key={idx}
                  onClick={() => setInput(prompt.prompt)}
                  className="block w-full text-left text-xs px-3 py-2 bg-gray-50 hover:bg-gray-100 rounded text-gray-700"
                >
                  {prompt.label}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((message, idx) => (
          <div
            key={idx}
            className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-md rounded-lg p-3 ${
                message.role === 'user'
                  ? 'bg-blue-600 text-white'
                  : 'bg-gray-100 text-gray-900'
              }`}
            >
              <p className="text-sm whitespace-pre-wrap">{message.content}</p>
              {message.suggestions && message.suggestions.length > 0 && (
                <div className="mt-2 space-y-1">
                  {message.suggestions.map((suggestion, sIdx) => (
                    <button
                      key={sIdx}
                      onClick={() => handleSuggestion(suggestion)}
                      className="block w-full text-left text-xs px-2 py-1 bg-white bg-opacity-20 hover:bg-opacity-30 rounded"
                    >
                      {suggestion.action}
                    </button>
                  ))}
                </div>
              )}
            </div>
          </div>
        ))}

        {isLoading && (
          <div className="flex justify-start">
            <div className="bg-gray-100 rounded-lg p-3">
              <div className="flex space-x-1">
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" />
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }} />
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }} />
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      <div className="p-4 border-t border-gray-200">
        <div className="flex gap-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault()
                handleSend()
              }
            }}
            placeholder="Ask a question..."
            className="flex-1 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-blue-500 focus:border-blue-500 text-sm"
            disabled={isLoading}
          />
          <button
            onClick={handleSend}
            disabled={!input.trim() || isLoading}
            className="btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Send
          </button>
        </div>
      </div>
    </div>
  )
}


import api from './api'
import { 
  QueryRequest, 
  QueryResponse, 
  MessageListResponse,
  StreamChunk 
} from '../types'

export const queryDatabase = async (request: QueryRequest): Promise<QueryResponse> => {
  const response = await api.post<QueryResponse>('/chat/query', request)
  return response.data
}

export const getHistory = async (sessionId: string, limit: number = 100): Promise<MessageListResponse> => {
  const response = await api.get<MessageListResponse>(`/chat/history/${sessionId}`, {
    params: { limit }
  })
  return response.data
}

export const queryDatabaseStream = async (
  request: QueryRequest,
  onChunk: (chunk: StreamChunk) => void,
  onError?: (error: Error) => void,
  onComplete?: () => void
): Promise<void> => {
  const response = await fetch('/api/chat/query/stream', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(request),
  })

  if (!response.ok) {
    throw new Error(`HTTP error! status: ${response.status}`)
  }

  const reader = response.body?.getReader()
  if (!reader) {
    throw new Error('No reader available')
  }

  const decoder = new TextDecoder()

  try {
    while (true) {
      const { done, value } = await reader.read()
      
      if (done) break

      const text = decoder.decode(value, { stream: true })
      const lines = text.split('\n')

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          const jsonStr = line.slice(6)
          if (jsonStr.trim()) {
            try {
              const chunk: StreamChunk = JSON.parse(jsonStr)
              onChunk(chunk)
            } catch (e) {
              console.error('Failed to parse chunk:', jsonStr, e)
            }
          }
        }
      }
    }
  } catch (error) {
    if (onError) {
      onError(error as Error)
    }
  } finally {
    reader.releaseLock()
    if (onComplete) {
      onComplete()
    }
  }
}

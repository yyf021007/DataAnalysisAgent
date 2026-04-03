import { create } from 'zustand'
import { Message, ChartData, StreamChunk } from '../types'
import { queryDatabaseStream } from '../services/chatService'
import { useSessionStore } from './sessionStore'

interface ChatState {
  isStreaming: boolean
  currentChart: ChartData | null
  currentSQL: string | null
  streamingContent: string
  error: string | null
  
  sendQuery: (sessionId: string, query: string) => Promise<void>
  clearChart: () => void
  clearError: () => void
}

export const useChatStore = create<ChatState>((set, get) => ({
  isStreaming: false,
  currentChart: null,
  currentSQL: null,
  streamingContent: '',
  error: null,
  
  sendQuery: async (sessionId: string, query: string) => {
    set({ 
      isStreaming: true, 
      streamingContent: '', 
      currentChart: null,
      currentSQL: null,
      error: null 
    })
    
    const userMessage: Message = {
      id: `temp-${Date.now()}`,
      session_id: sessionId,
      role: 'user',
      content: query,
      sql_query: null,
      query_result: null,
      created_at: new Date().toISOString()
    }
    
    useSessionStore.getState().loadHistory(sessionId)
    
    try {
      await queryDatabaseStream(
        { session_id: sessionId, query },
        (chunk: StreamChunk) => {
          switch (chunk.type) {
            case 'thinking':
              set(state => ({ 
                streamingContent: state.streamingContent + chunk.content + '\n' 
              }))
              break
            case 'sql':
              set({ currentSQL: chunk.content })
              break
            case 'result':
              break
            case 'chart':
              if (chunk.data) {
                set({ currentChart: chunk.data as ChartData })
              }
              break
            case 'answer':
              if (chunk.content) {
                set(state => ({ 
                  streamingContent: state.streamingContent + chunk.content 
                }))
              }
              break
            case 'error':
              set({ error: chunk.content })
              break
            case 'done':
              useSessionStore.getState().loadHistory(sessionId)
              break
          }
        },
        (error) => {
          set({ 
            error: error.message,
            isStreaming: false 
          })
        },
        () => {
          set({ isStreaming: false })
        }
      )
    } catch (error) {
      set({ 
        error: (error as Error).message,
        isStreaming: false 
      })
    }
  },
  
  clearChart: () => set({ currentChart: null }),
  clearError: () => set({ error: null })
}))

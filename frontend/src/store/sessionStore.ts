import { create } from 'zustand'
import { Session, Message, ChartData, StreamChunk } from '../types'
import { 
  createSession as apiCreateSession,
  getSessions as apiGetSessions,
  deleteSession as apiDeleteSession,
  updateSession as apiUpdateSession
} from '../services/sessionService'
import { 
  queryDatabaseStream, 
  getHistory as apiGetHistory 
} from '../services/chatService'

interface SessionState {
  sessions: Session[]
  currentSession: Session | null
  messages: Message[]
  isLoading: boolean
  error: string | null
  
  loadSessions: () => Promise<void>
  createSession: (title?: string) => Promise<Session>
  selectSession: (session: Session) => void
  deleteSession: (sessionId: string) => Promise<void>
  updateSessionTitle: (sessionId: string, title: string) => Promise<void>
  loadHistory: (sessionId: string) => Promise<void>
  clearError: () => void
}

export const useSessionStore = create<SessionState>((set, get) => ({
  sessions: [],
  currentSession: null,
  messages: [],
  isLoading: false,
  error: null,
  
  loadSessions: async () => {
    set({ isLoading: true, error: null })
    try {
      const response = await apiGetSessions()
      set({ 
        sessions: response.sessions,
        isLoading: false 
      })
    } catch (error) {
      set({ 
        error: (error as Error).message,
        isLoading: false 
      })
    }
  },
  
  createSession: async (title?: string) => {
    set({ isLoading: true, error: null })
    try {
      const session = await apiCreateSession(title)
      set(state => ({
        sessions: [session, ...state.sessions],
        currentSession: session,
        messages: [],
        isLoading: false
      }))
      return session
    } catch (error) {
      set({ 
        error: (error as Error).message,
        isLoading: false 
      })
      throw error
    }
  },
  
  selectSession: (session: Session) => {
    set({ currentSession: session })
    get().loadHistory(session.id)
  },
  
  deleteSession: async (sessionId: string) => {
    set({ isLoading: true, error: null })
    try {
      await apiDeleteSession(sessionId)
      set(state => ({
        sessions: state.sessions.filter(s => s.id !== sessionId),
        currentSession: state.currentSession?.id === sessionId ? null : state.currentSession,
        messages: state.currentSession?.id === sessionId ? [] : state.messages,
        isLoading: false
      }))
    } catch (error) {
      set({ 
        error: (error as Error).message,
        isLoading: false 
      })
    }
  },
  
  updateSessionTitle: async (sessionId: string, title: string) => {
    try {
      const updated = await apiUpdateSession(sessionId, title)
      set(state => ({
        sessions: state.sessions.map(s => s.id === sessionId ? updated : s),
        currentSession: state.currentSession?.id === sessionId ? updated : state.currentSession
      }))
    } catch (error) {
      set({ error: (error as Error).message })
    }
  },
  
  loadHistory: async (sessionId: string) => {
    set({ isLoading: true, error: null })
    try {
      const response = await apiGetHistory(sessionId)
      set({ 
        messages: response.messages,
        isLoading: false 
      })
    } catch (error) {
      set({ 
        error: (error as Error).message,
        isLoading: false 
      })
    }
  },
  
  clearError: () => set({ error: null })
}))

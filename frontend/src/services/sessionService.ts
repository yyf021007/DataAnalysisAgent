import api from './api'
import { 
  Session, 
  SessionCreate, 
  SessionListResponse,
  SessionUpdate 
} from '../types'

export const createSession = async (title?: string): Promise<Session> => {
  const response = await api.post<Session>('/sessions', { title })
  return response.data
}

export const getSessions = async (limit: number = 50, offset: number = 0): Promise<SessionListResponse> => {
  const response = await api.get<SessionListResponse>('/sessions', {
    params: { limit, offset }
  })
  return response.data
}

export const getSession = async (sessionId: string): Promise<Session> => {
  const response = await api.get<Session>(`/sessions/${sessionId}`)
  return response.data
}

export const updateSession = async (sessionId: string, title: string): Promise<Session> => {
  const response = await api.patch<Session>(`/sessions/${sessionId}`, { title })
  return response.data
}

export const deleteSession = async (sessionId: string): Promise<{ success: boolean; message: string }> => {
  const response = await api.delete<{ success: boolean; message: string }>(`/sessions/${sessionId}`)
  return response.data
}

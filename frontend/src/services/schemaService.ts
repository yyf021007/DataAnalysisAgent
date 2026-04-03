import api from './api'
import { TablesResponse, TableSchema, SampleDataResponse } from '../types'

export const getTables = async (): Promise<TablesResponse> => {
  const response = await api.get<TablesResponse>('/schema/tables')
  return response.data
}

export const getTableSchema = async (tableName: string): Promise<TableSchema> => {
  const response = await api.get<TableSchema>(`/schema/${tableName}`)
  return response.data
}

export const getSampleData = async (tableName: string, limit: number = 5): Promise<SampleDataResponse> => {
  const response = await api.get<SampleDataResponse>(`/schema/sample/${tableName}`, {
    params: { limit }
  })
  return response.data
}

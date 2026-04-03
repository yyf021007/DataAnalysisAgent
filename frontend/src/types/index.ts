export interface HealthResponse {
  status: string
  message: string
  version: string
}

export interface Session {
  id: string
  title: string | null
  created_at: string
  updated_at: string
}

export interface SessionCreate {
  title?: string
}

export interface SessionUpdate {
  title?: string
}

export interface SessionListResponse {
  sessions: Session[]
  total: number
}

export interface Message {
  id: string
  session_id: string
  role: 'user' | 'assistant' | 'system'
  content: string
  sql_query: string | null
  query_result: string | null
  created_at: string
}

export interface MessageListResponse {
  messages: Message[]
  total: number
}

export interface QueryRequest {
  session_id: string
  query: string
  stream?: boolean
}

export interface QueryResult {
  sql: string
  explanation: string | null
  columns: string[]
  rows: Record<string, any>[]
  row_count: number
}

export interface QueryResponse {
  success: boolean
  message: Message
  query_result: QueryResult | null
  chart: ChartData | null
  answer: string | null
  token_usage: {
    prompt_tokens: number
    completion_tokens: number
    total_tokens: number
  } | null
}

export interface ChartData {
  type: 'bar' | 'line' | 'pie' | 'table'
  title: string
  labels: string[]
  datasets: ChartDataset[]
}

export interface ChartDataset {
  label: string
  data: any[]
  backgroundColor: any
}

export type StreamChunkType = 
  | 'thinking' 
  | 'schema' 
  | 'sql' 
  | 'sql_corrected' 
  | 'tool_call' 
  | 'result' 
  | 'chart' 
  | 'answer' 
  | 'error' 
  | 'done'

export interface StreamChunk {
  type: StreamChunkType
  content: string | null
  data: Record<string, any> | null
}

export interface TableSchema {
  table_name: string
  columns: {
    cid: number
    name: string
    type: string
    notnull: number
    dflt_value: string | null
    pk: number
  }[]
  row_count: number
}

export interface SampleDataResponse {
  table_name: string
  data: Record<string, any>[]
  count: number
}

export interface TablesResponse {
  tables: string[]
  total: number
}

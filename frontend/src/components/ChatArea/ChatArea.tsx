import { useState, useRef, useEffect } from 'react'
import { Send, Loader2 } from 'lucide-react'
import { useSessionStore, useChatStore } from '../../store'

const ChatArea: React.FC = () => {
  const { currentSession, messages, isLoading: sessionLoading } = useSessionStore()
  const { isStreaming, streamingContent, currentSQL, sendQuery } = useChatStore()
  
  const [input, setInput] = useState('')
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLTextAreaElement>(null)

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, streamingContent])

  const handleSend = async () => {
    if (!input.trim() || !currentSession || isStreaming) return

    const query = input.trim()
    setInput('')
    
    await sendQuery(currentSession.id, query)
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  const formatTime = (dateStr: string) => {
    return new Date(dateStr).toLocaleTimeString('zh-CN', {
      hour: '2-digit',
      minute: '2-digit'
    })
  }

  return (
    <div className="flex flex-col h-full">
      <div className="px-6 py-4 border-b border-gray-200 bg-white">
        <h2 className="text-lg font-medium text-gray-800">
          {currentSession?.title || '智能问答'}
        </h2>
        <p className="text-sm text-gray-500">
          {currentSession 
            ? `会话ID: ${currentSession.id.slice(0, 8)}...` 
            : '请选择或创建一个会话'}
        </p>
      </div>
      
      <div className="flex-1 overflow-y-auto p-6">
        {!currentSession ? (
          <div className="flex flex-col items-center justify-center h-full text-gray-400">
            <p>请从左侧选择一个会话，或创建新会话开始对话</p>
          </div>
        ) : messages.length === 0 && !isStreaming ? (
          <div className="flex flex-col items-center justify-center h-full text-gray-400">
            <p>开始输入您的问题，例如：</p>
            <ul className="mt-4 space-y-2 text-sm">
              <li>• 查询所有产品的名称和价格</li>
              <li>• 统计每个产品类别的销售总额</li>
              <li>• 查询销售额最高的3个产品</li>
            </ul>
          </div>
        ) : (
          <div className="max-w-3xl mx-auto space-y-6">
            {messages.map((message) => (
              <div
                key={message.id}
                className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                <div
                  className={`max-w-[80%] px-4 py-3 rounded-2xl ${
                    message.role === 'user'
                      ? 'bg-primary-600 text-white rounded-tr-md'
                      : 'bg-gray-100 text-gray-800 rounded-tl-md'
                  }`}
                >
                  <p className="text-sm whitespace-pre-wrap">{message.content}</p>
                  {message.sql_query && (
                    <div className="mt-2 p-2 bg-gray-800 rounded text-xs text-green-400 font-mono overflow-x-auto">
                      {message.sql_query}
                    </div>
                  )}
                  <p className="text-xs mt-1 opacity-60">{formatTime(message.created_at)}</p>
                </div>
              </div>
            ))}
            
            {isStreaming && (
              <div className="flex justify-start">
                <div className="max-w-[80%] bg-gray-100 text-gray-800 px-4 py-3 rounded-2xl rounded-tl-md">
                  {currentSQL && (
                    <div className="mb-2 p-2 bg-gray-800 rounded text-xs text-green-400 font-mono overflow-x-auto">
                      {currentSQL}
                    </div>
                  )}
                  {streamingContent && (
                    <p className="text-sm whitespace-pre-wrap">{streamingContent}</p>
                  )}
                  {!streamingContent && !currentSQL && (
                    <div className="flex items-center gap-2 text-gray-500">
                      <Loader2 size={16} className="animate-spin" />
                      <span className="text-sm">思考中...</span>
                    </div>
                  )}
                </div>
              </div>
            )}
            
            <div ref={messagesEndRef} />
          </div>
        )}
      </div>
      
      <div className="p-4 border-t border-gray-200 bg-white">
        <div className="max-w-3xl mx-auto">
          <div className="flex items-center gap-3">
            <textarea
              ref={inputRef}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder={currentSession ? "输入您的问题..." : "请先选择一个会话"}
              disabled={!currentSession || isStreaming}
              rows={1}
              className="flex-1 px-4 py-3 border border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent resize-none disabled:bg-gray-100 disabled:cursor-not-allowed"
              style={{ minHeight: '48px', maxHeight: '120px' }}
            />
            <button
              onClick={handleSend}
              disabled={!input.trim() || !currentSession || isStreaming}
              className="p-3 bg-primary-600 hover:bg-primary-700 disabled:bg-gray-300 text-white rounded-xl transition-colors disabled:cursor-not-allowed"
            >
              {isStreaming ? (
                <Loader2 size={20} className="animate-spin" />
              ) : (
                <Send size={20} />
              )}
            </button>
          </div>
          <p className="text-xs text-gray-400 mt-2 text-center">
            按 Enter 发送，Shift + Enter 换行
          </p>
        </div>
      </div>
    </div>
  )
}

export default ChatArea

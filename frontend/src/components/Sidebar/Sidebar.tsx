import { useEffect } from 'react'
import { Plus, MessageSquare, Trash2 } from 'lucide-react'
import { useSessionStore } from '../../store'
import { Session } from '../../types'

const Sidebar: React.FC = () => {
  const { 
    sessions, 
    currentSession, 
    isLoading,
    loadSessions, 
    createSession, 
    selectSession,
    deleteSession 
  } = useSessionStore()

  useEffect(() => {
    loadSessions()
  }, [loadSessions])

  const handleNewSession = async () => {
    await createSession('新对话')
  }

  const handleSelectSession = (session: Session) => {
    selectSession(session)
  }

  const handleDeleteSession = async (e: React.MouseEvent, sessionId: string) => {
    e.stopPropagation()
    if (confirm('确定要删除这个会话吗？')) {
      await deleteSession(sessionId)
    }
  }

  const formatDate = (dateStr: string) => {
    const date = new Date(dateStr)
    return date.toLocaleDateString('zh-CN', {
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    })
  }

  return (
    <div className="flex flex-col h-full">
      <div className="p-4 border-b border-gray-200">
        <h1 className="text-lg font-semibold text-gray-800">NL2SQL Agent</h1>
        <p className="text-xs text-gray-500 mt-1">智能数据分析系统</p>
      </div>
      
      <div className="p-3">
        <button 
          onClick={handleNewSession}
          disabled={isLoading}
          className="w-full flex items-center justify-center gap-2 px-4 py-2 bg-primary-600 hover:bg-primary-700 disabled:bg-primary-400 text-white rounded-lg transition-colors"
        >
          <Plus size={18} />
          <span>新建对话</span>
        </button>
      </div>
      
      <div className="flex-1 overflow-y-auto p-3">
        <div className="text-xs text-gray-500 mb-2 px-2">
          会话列表 ({sessions.length})
        </div>
        
        {isLoading && sessions.length === 0 ? (
          <div className="text-center text-gray-400 py-4">
            加载中...
          </div>
        ) : sessions.length === 0 ? (
          <div className="text-center text-gray-400 py-4">
            暂无会话，点击上方按钮创建
          </div>
        ) : (
          <div className="space-y-1">
            {sessions.map((session) => (
              <div
                key={session.id}
                onClick={() => handleSelectSession(session)}
                className={`group flex items-center justify-between px-3 py-2 rounded-lg cursor-pointer transition-colors ${
                  currentSession?.id === session.id
                    ? 'bg-primary-50 text-primary-700'
                    : 'hover:bg-gray-100 text-gray-700'
                }`}
              >
                <div className="flex items-center gap-3 flex-1 min-w-0">
                  <MessageSquare size={16} className="flex-shrink-0" />
                  <div className="flex-1 min-w-0">
                    <div className="text-sm truncate">{session.title || '新对话'}</div>
                    <div className="text-xs text-gray-400">{formatDate(session.updated_at)}</div>
                  </div>
                </div>
                <button
                  onClick={(e) => handleDeleteSession(e, session.id)}
                  className="opacity-0 group-hover:opacity-100 p-1 hover:bg-gray-200 rounded transition-all"
                >
                  <Trash2 size={14} className="text-gray-400 hover:text-red-500" />
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
      
      <div className="p-3 border-t border-gray-200">
        <div className="text-xs text-gray-400 text-center">
          Phase 3 - 后端接口完成
        </div>
      </div>
    </div>
  )
}

export default Sidebar

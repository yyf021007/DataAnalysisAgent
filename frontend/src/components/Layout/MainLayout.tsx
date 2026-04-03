import { ReactNode } from 'react'
import Sidebar from '../Sidebar/Sidebar'
import ChatArea from '../ChatArea/ChatArea'
import ChartPanel from '../Visualization/ChartPanel'

interface MainLayoutProps {
  children?: ReactNode
}

const MainLayout: React.FC<MainLayoutProps> = () => {
  return (
    <div className="flex h-screen bg-gray-50">
      <div className="w-64 flex-shrink-0 border-r border-gray-200 bg-white">
        <Sidebar />
      </div>
      
      <div className="flex-1 flex flex-col min-w-0">
        <ChatArea />
      </div>
      
      <div className="w-96 flex-shrink-0 border-l border-gray-200 bg-white">
        <ChartPanel />
      </div>
    </div>
  )
}

export default MainLayout

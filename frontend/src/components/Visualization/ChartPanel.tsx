import { BarChart, LineChart, PieChart, XAxis, YAxis, CartesianGrid, Tooltip, Legend, Bar, Line, Pie, Cell, ResponsiveContainer, PieChart as RechartsPieChart } from 'recharts'
import { BarChart3 } from 'lucide-react'
import { useChatStore } from '../../store'
import { ChartData } from '../../types'

const COLORS = ['#3b82f6', '#ef4444', '#10b981', '#f59e0b', '#8b5cf6', '#ec4899', '#06b6d4', '#84cc16', '#f97316', '#6366f1']

const ChartPanel: React.FC = () => {
  const { currentChart } = useChatStore()

  const renderChart = (chartData: ChartData) => {
    const data = chartData.labels.map((label, index) => {
      const dataPoint: Record<string, any> = { name: label }
      chartData.datasets.forEach((dataset) => {
        dataPoint[dataset.label] = dataset.data[index]
      })
      return dataPoint
    })

    switch (chartData.type) {
      case 'bar':
        return (
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={data}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" tick={{ fontSize: 12 }} />
              <YAxis tick={{ fontSize: 12 }} />
              <Tooltip />
              <Legend />
              {chartData.datasets.map((dataset, index) => (
                <Bar key={index} dataKey={dataset.label} fill={COLORS[index % COLORS.length]} />
              ))}
            </BarChart>
          </ResponsiveContainer>
        )
      
      case 'line':
        return (
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={data}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" tick={{ fontSize: 12 }} />
              <YAxis tick={{ fontSize: 12 }} />
              <Tooltip />
              <Legend />
              {chartData.datasets.map((dataset, index) => (
                <Line 
                  key={index} 
                  type="monotone" 
                  dataKey={dataset.label} 
                  stroke={COLORS[index % COLORS.length]} 
                  strokeWidth={2}
                />
              ))}
            </LineChart>
          </ResponsiveContainer>
        )
      
      case 'pie':
        const pieData = chartData.labels.map((label, index) => ({
          name: label,
          value: chartData.datasets[0]?.data[index] || 0
        }))
        
        return (
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={pieData}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                outerRadius={100}
                fill="#8884d8"
                dataKey="value"
              >
                {pieData.map((_, index) => (
                  <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        )
      
      case 'table':
      default:
        return (
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  {chartData.labels.map((label, index) => (
                    <th
                      key={index}
                      className="px-3 py-2 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
                    >
                      {label}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {chartData.datasets[0]?.data.slice(0, 10).map((row: any, rowIndex: number) => (
                  <tr key={rowIndex}>
                    {Array.isArray(row) ? row.map((cell: any, cellIndex: number) => (
                      <td key={cellIndex} className="px-3 py-2 whitespace-nowrap text-sm text-gray-900">
                        {String(cell)}
                      </td>
                    )) : (
                      <td className="px-3 py-2 whitespace-nowrap text-sm text-gray-900">
                        {String(row)}
                      </td>
                    )}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )
    }
  }

  return (
    <div className="flex flex-col h-full">
      <div className="px-4 py-4 border-b border-gray-200">
        <h2 className="text-lg font-medium text-gray-800">数据可视化</h2>
        <p className="text-sm text-gray-500">查询结果图表展示</p>
      </div>
      
      <div className="flex-1 overflow-y-auto p-4">
        {currentChart ? (
          <div className="space-y-4">
            <h3 className="text-sm font-medium text-gray-700">{currentChart.title}</h3>
            {renderChart(currentChart)}
          </div>
        ) : (
          <div className="flex flex-col items-center justify-center h-full text-gray-400">
            <BarChart3 size={48} strokeWidth={1.5} />
            <p className="mt-4 text-sm">暂无图表数据</p>
            <p className="mt-1 text-xs">执行查询后将在此显示图表</p>
          </div>
        )}
      </div>
      
      <div className="p-4 border-t border-gray-200">
        <div className="flex gap-2">
          <button className="flex-1 px-3 py-2 text-sm bg-gray-100 hover:bg-gray-200 text-gray-700 rounded-lg transition-colors">
            柱状图
          </button>
          <button className="flex-1 px-3 py-2 text-sm bg-gray-100 hover:bg-gray-200 text-gray-700 rounded-lg transition-colors">
            折线图
          </button>
          <button className="flex-1 px-3 py-2 text-sm bg-gray-100 hover:bg-gray-200 text-gray-700 rounded-lg transition-colors">
            饼图
          </button>
        </div>
      </div>
    </div>
  )
}

export default ChartPanel

# NL2SQL Agent - 智能数据分析系统

基于大语言模型的自然语言转 SQL 查询系统，支持通过自然语言与数据库交互，自动生成 SQL、执行查询并可视化展示结果。

## 功能特性

- **自然语言查询**：使用中文描述查询需求，自动转换为 SQL
- **智能 SQL 生成**：基于 Qwen3 大模型，自动生成正确的 SQL 语句
- **自动执行查询**：生成的 SQL 自动在数据库中执行
- **数据可视化**：支持柱状图、折线图、饼图、表格等多种图表类型
- **会话管理**：支持多会话管理，保持对话上下文
- **流式响应**：实时展示查询过程和结果
- **上下文记忆**：支持多轮对话，保持上下文连贯

## 技术栈

### 后端
- **框架**：FastAPI
- **大模型**：阿里云百炼 Qwen3-max
- **Agent 框架**：LangChain
- **数据库**：SQLite3
- **其他**：Pydantic、Uvicorn、SSE

### 前端
- **框架**：React 18 + TypeScript
- **构建工具**：Vite
- **状态管理**：Zustand
- **图表库**：Recharts
- **样式**：Tailwind CSS
- **HTTP 客户端**：Axios

## 项目结构

```
NL2SQLAgent/
├── backend/                    # 后端代码
│   ├── app/
│   │   ├── api/               # API 路由
│   │   │   └── routes/
│   │   │       ├── chat.py    # 聊天查询接口
│   │   │       ├── session.py # 会话管理接口
│   │   │       └── visualization.py # 可视化接口
│   │   ├── core/              # 核心模块
│   │   │   ├── agent/         # SQL Agent
│   │   │   ├── database/      # 数据库操作
│   │   │   ├── llm/           # LLM 接入
│   │   │   └── memory/        # 上下文记忆
│   │   ├── schemas/           # 数据模型
│   │   ├── services/          # 业务服务
│   │   ├── config.py          # 配置管理
│   │   └── main.py            # 应用入口
│   ├── data/
│   │   └── sample.db          # SQLite 数据库
│   ├── requirements.txt
│   └── .env
│
├── frontend/                   # 前端代码
│   ├── src/
│   │   ├── components/        # React 组件
│   │   │   ├── ChatArea/      # 聊天区域
│   │   │   ├── Layout/        # 布局组件
│   │   │   ├── Sidebar/       # 侧边栏
│   │   │   └── Visualization/ # 可视化组件
│   │   ├── services/          # API 服务
│   │   ├── store/             # 状态管理
│   │   ├── types/             # TypeScript 类型
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   └── vite.config.ts
│
└── README.md
```

## 快速开始

### 环境要求

- Python 3.10+
- Node.js 18+
- npm 或 yarn

### 后端安装与启动

```bash
# 进入后端目录
cd backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
.\venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件，填入你的 DASHSCOPE_API_KEY

# 初始化数据库
python init_db.py

# 启动服务
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 前端安装与启动

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

### 访问应用

- 前端界面：http://localhost:5173
- API 文档：http://localhost:8000/docs

## 配置说明

### 后端配置 (.env)

```env
# 阿里云百炼 API Key
DASHSCOPE_API_KEY=your_api_key_here

# 数据库路径
DATABASE_URL=sqlite:///./data/sample.db

# 密钥
SECRET_KEY=your_secret_key_here

# 调试模式
DEBUG=true
```

## 使用示例

### 基础查询

```
查询所有产品的名称和价格
```

### 条件筛选

```
查询价格超过5000元的产品
```

### 排序查询

```
查询销售额最高的5个产品
```

### 聚合统计

```
统计每个产品类别的销售总额
```

### 区域查询

```
查询北京地区的销售记录
```

## API 接口

### 会话管理

| 方法 | 路径 | 说明 |
|-----|------|------|
| POST | `/api/sessions` | 创建会话 |
| GET | `/api/sessions` | 获取会话列表 |
| GET | `/api/sessions/{id}` | 获取会话详情 |
| DELETE | `/api/sessions/{id}` | 删除会话 |

### 聊天查询

| 方法 | 路径 | 说明 |
|-----|------|------|
| POST | `/api/chat/query` | 查询数据库 |
| POST | `/api/chat/query/stream` | 流式查询 |
| GET | `/api/chat/history/{id}` | 获取对话历史 |

### 数据可视化

| 方法 | 路径 | 说明 |
|-----|------|------|
| GET | `/api/schema/tables` | 获取表列表 |
| GET | `/api/schema/{table}` | 获取表结构 |

## 数据库结构

### 业务表

| 表名 | 说明 | 数据量 |
|-----|------|-------|
| products | 产品信息 | 10 条 |
| sales | 销售记录 | 100 条 |
| employees | 员工信息 | 10 条 |

### 系统表

| 表名 | 说明 |
|-----|------|
| sessions | 会话管理 |
| messages | 消息记录 |

## 开发指南

### 添加新的查询类型

1. 在 `backend/app/core/agent/prompts.py` 中更新 Prompt
2. 在 `backend/app/core/agent/sql_agent.py` 中添加处理逻辑

### 添加新的图表类型

1. 在 `frontend/src/components/Visualization/ChartPanel.tsx` 中添加图表组件
2. 在 `frontend/src/types/index.ts` 中更新类型定义

### 扩展数据库

1. 修改 `backend/init_db.py` 添加新表和数据
2. 重新运行 `python init_db.py`

## 注意事项

1. **API Key 安全**：请勿将 `.env` 文件提交到版本控制
2. **SQL 注入防护**：系统仅允许执行 SELECT 查询
3. **Token 消耗**：每次查询会消耗大模型 Token，请注意成本控制
4. **并发限制**：大模型 API 有调用频率限制，请勿过于频繁请求

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！

## 联系方式

如有问题，请提交 Issue 或联系项目维护者。

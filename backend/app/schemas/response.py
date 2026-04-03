from pydantic import BaseModel, Field
from typing import Optional, List, Any, Dict
from datetime import datetime
from enum import Enum


class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class ChartType(str, Enum):
    BAR = "bar"
    LINE = "line"
    PIE = "pie"
    TABLE = "table"


class SessionBase(BaseModel):
    title: Optional[str] = None


class SessionCreate(SessionBase):
    pass


class SessionUpdate(SessionBase):
    pass


class SessionResponse(SessionBase):
    id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SessionListResponse(BaseModel):
    sessions: List[SessionResponse]
    total: int


class MessageBase(BaseModel):
    content: str


class MessageCreate(MessageBase):
    pass


class MessageResponse(BaseModel):
    id: str
    session_id: str
    role: MessageRole
    content: str
    sql_query: Optional[str] = None
    query_result: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class MessageListResponse(BaseModel):
    messages: List[MessageResponse]
    total: int


class QueryRequest(BaseModel):
    session_id: str = Field(..., description="会话ID")
    query: str = Field(..., description="用户自然语言查询")
    stream: bool = Field(default=True, description="是否流式输出")


class ChartRecommendation(BaseModel):
    type: ChartType = Field(..., description="图表类型")
    title: str = Field(..., description="图表标题")
    x_axis: Optional[str] = Field(None, description="X轴字段")
    y_axis: Optional[str] = Field(None, description="Y轴字段")


class ChartDataset(BaseModel):
    label: str = Field(..., description="数据集标签")
    data: List[Any] = Field(..., description="数据值")
    backgroundColor: Optional[Any] = Field(None, description="背景色")


class ChartData(BaseModel):
    type: ChartType = Field(..., description="图表类型")
    title: str = Field(..., description="图表标题")
    labels: List[str] = Field(..., description="X轴标签")
    datasets: List[ChartDataset] = Field(..., description="数据集")


class QueryResult(BaseModel):
    sql: str = Field(..., description="执行的SQL语句")
    explanation: Optional[str] = Field(None, description="SQL解释")
    columns: List[str] = Field(default_factory=list, description="列名")
    rows: List[Dict[str, Any]] = Field(default_factory=list, description="数据行")
    row_count: int = Field(default=0, description="总行数")


class QueryResponse(BaseModel):
    success: bool = Field(..., description="是否成功")
    message: MessageResponse = Field(..., description="消息响应")
    query_result: Optional[QueryResult] = Field(None, description="查询结果")
    chart: Optional[ChartData] = Field(None, description="图表数据")
    answer: Optional[str] = Field(None, description="自然语言回答")
    token_usage: Optional[Dict[str, int]] = Field(None, description="Token使用量")


class StreamChunkType(str, Enum):
    THINKING = "thinking"
    SCHEMA = "schema"
    SQL = "sql"
    SQL_CORRECTED = "sql_corrected"
    TOOL_CALL = "tool_call"
    RESULT = "result"
    CHART = "chart"
    ANSWER = "answer"
    ERROR = "error"
    DONE = "done"


class StreamChunk(BaseModel):
    type: StreamChunkType = Field(..., description="块类型")
    content: Optional[str] = Field(None, description="内容")
    data: Optional[Dict[str, Any]] = Field(None, description="数据")


class HealthResponse(BaseModel):
    status: str
    message: str
    version: str


class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None

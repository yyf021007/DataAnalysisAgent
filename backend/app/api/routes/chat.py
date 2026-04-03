from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from typing import Optional
import json
from app.schemas import (
    QueryRequest,
    QueryResponse,
    MessageListResponse,
    StreamChunk,
    StreamChunkType,
    MessageResponse,
    QueryResult,
    ChartData,
)
from app.services import session_service, message_service
from app.core.agent import get_sql_agent
from app.core.memory import get_conversation_memory

router = APIRouter()


@router.post("/query", response_model=QueryResponse, summary="查询数据库")
async def query_database(request: QueryRequest):
    session = session_service.get_session(request.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")
    
    message_service.add_message(
        session_id=request.session_id,
        role="user",
        content=request.query
    )
    
    conversation_memory = get_conversation_memory()
    history = conversation_memory.format_history_for_llm(request.session_id)
    
    sql_agent = get_sql_agent()
    result = sql_agent.query(request.query, history)
    
    query_result = None
    chart_data = None
    
    if result.get('query_result'):
        qr = result['query_result']
        query_result = QueryResult(
            sql=qr['sql'],
            explanation=qr.get('explanation'),
            columns=qr['columns'],
            rows=qr['rows'],
            row_count=qr['row_count']
        )
    
    if result.get('chart'):
        chart_data = ChartData(**result['chart'])
    
    assistant_message = message_service.add_message(
        session_id=request.session_id,
        role="assistant",
        content=result.get('answer', ''),
        sql_query=query_result.sql if query_result else None,
        query_result=json.dumps(query_result.rows) if query_result else None
    )
    
    return QueryResponse(
        success=not result.get('error'),
        message=assistant_message,
        query_result=query_result,
        chart=chart_data,
        answer=result.get('answer'),
        token_usage=result.get('token_usage')
    )


@router.get("/history/{session_id}", response_model=MessageListResponse, summary="获取对话历史")
async def get_history(session_id: str, limit: int = 100):
    session = session_service.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")
    
    return message_service.get_messages(session_id, limit=limit)


@router.post("/query/stream", summary="流式查询数据库")
async def query_database_stream(request: QueryRequest):
    session = session_service.get_session(request.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")
    
    message_service.add_message(
        session_id=request.session_id,
        role="user",
        content=request.query
    )
    
    async def generate():
        conversation_memory = get_conversation_memory()
        history = conversation_memory.format_history_for_llm(request.session_id)
        
        sql_agent = get_sql_agent()
        
        collected_data = {
            "sql": None,
            "result": None,
            "chart": None,
            "answer": None
        }
        
        for chunk in sql_agent.query_stream(request.query, history):
            chunk_type = chunk.get('type')
            
            if chunk_type == 'sql':
                collected_data['sql'] = chunk.get('content')
            elif chunk_type == 'result':
                collected_data['result'] = chunk.get('data')
            elif chunk_type == 'chart':
                collected_data['chart'] = chunk.get('data')
            elif chunk_type == 'answer':
                collected_data['answer'] = chunk.get('content')
            
            stream_chunk = StreamChunk(
                type=StreamChunkType(chunk_type),
                content=chunk.get('content'),
                data=chunk.get('data')
            )
            
            yield f"data: {stream_chunk.model_dump_json()}\n\n"
        
        if collected_data['answer']:
            message_service.add_message(
                session_id=request.session_id,
                role="assistant",
                content=collected_data['answer'],
                sql_query=collected_data['sql'],
                query_result=json.dumps(collected_data['result']) if collected_data['result'] else None
            )
    
    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        }
    )

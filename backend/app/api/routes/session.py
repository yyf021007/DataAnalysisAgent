from fastapi import APIRouter, HTTPException
from typing import List
from app.schemas import (
    SessionCreate,
    SessionUpdate,
    SessionResponse,
    SessionListResponse,
)
from app.services import session_service

router = APIRouter()


@router.post("", response_model=SessionResponse, summary="创建新会话")
async def create_session(data: SessionCreate = None):
    title = data.title if data else None
    session = session_service.create_session(title=title)
    return session


@router.get("", response_model=SessionListResponse, summary="获取会话列表")
async def list_sessions(limit: int = 50, offset: int = 0):
    return session_service.list_sessions(limit=limit, offset=offset)


@router.get("/{session_id}", response_model=SessionResponse, summary="获取会话详情")
async def get_session(session_id: str):
    session = session_service.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")
    return session


@router.patch("/{session_id}", response_model=SessionResponse, summary="更新会话")
async def update_session(session_id: str, data: SessionUpdate):
    session = session_service.update_session(session_id, title=data.title)
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")
    return session


@router.delete("/{session_id}", summary="删除会话")
async def delete_session(session_id: str):
    success = session_service.delete_session(session_id)
    if not success:
        raise HTTPException(status_code=404, detail="会话不存在")
    return {"success": True, "message": "会话已删除"}

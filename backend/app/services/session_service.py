from typing import List, Optional
from datetime import datetime
from app.core.database import session_model, message_model
from app.schemas import (
    SessionCreate,
    SessionUpdate,
    SessionResponse,
    SessionListResponse,
    MessageResponse,
    MessageListResponse,
)


class SessionService:
    def create_session(self, title: str = None) -> SessionResponse:
        session = session_model.create(title=title)
        return SessionResponse(
            id=session['id'],
            title=session['title'],
            created_at=datetime.fromisoformat(session['created_at']),
            updated_at=datetime.fromisoformat(session['updated_at'])
        )
    
    def get_session(self, session_id: str) -> Optional[SessionResponse]:
        session = session_model.get_by_id(session_id)
        if not session:
            return None
        
        return SessionResponse(
            id=session['id'],
            title=session['title'],
            created_at=datetime.fromisoformat(session['created_at']),
            updated_at=datetime.fromisoformat(session['updated_at'])
        )
    
    def list_sessions(self, limit: int = 50, offset: int = 0) -> SessionListResponse:
        sessions = session_model.get_all(limit=limit, offset=offset)
        total = session_model.count()
        
        return SessionListResponse(
            sessions=[
                SessionResponse(
                    id=s['id'],
                    title=s['title'],
                    created_at=datetime.fromisoformat(s['created_at']),
                    updated_at=datetime.fromisoformat(s['updated_at'])
                ) for s in sessions
            ],
            total=total
        )
    
    def update_session(self, session_id: str, title: str = None) -> Optional[SessionResponse]:
        session = session_model.update(session_id, title=title)
        if not session:
            return None
        
        return SessionResponse(
            id=session['id'],
            title=session['title'],
            created_at=datetime.fromisoformat(session['created_at']),
            updated_at=datetime.fromisoformat(session['updated_at'])
        )
    
    def delete_session(self, session_id: str) -> bool:
        return session_model.delete(session_id)


class MessageService:
    def add_message(
        self,
        session_id: str,
        role: str,
        content: str,
        sql_query: str = None,
        query_result: str = None
    ) -> MessageResponse:
        message = message_model.create(
            session_id=session_id,
            role=role,
            content=content,
            sql_query=sql_query,
            query_result=query_result
        )
        
        return MessageResponse(
            id=message['id'],
            session_id=message['session_id'],
            role=message['role'],
            content=message['content'],
            sql_query=message['sql_query'],
            query_result=message['query_result'],
            created_at=datetime.fromisoformat(message['created_at'])
        )
    
    def get_messages(self, session_id: str, limit: int = 100) -> MessageListResponse:
        messages = message_model.get_by_session(session_id, limit=limit)
        total = message_model.count_by_session(session_id)
        
        return MessageListResponse(
            messages=[
                MessageResponse(
                    id=m['id'],
                    session_id=m['session_id'],
                    role=m['role'],
                    content=m['content'],
                    sql_query=m['sql_query'],
                    query_result=m['query_result'],
                    created_at=datetime.fromisoformat(m['created_at'])
                ) for m in messages
            ],
            total=total
        )
    
    def get_session_history(self, session_id: str, limit: int = 20) -> List[dict]:
        messages = message_model.get_by_session(session_id, limit=limit)
        
        history = []
        for m in messages:
            history.append({
                "role": m['role'],
                "content": m['content']
            })
        
        return history


session_service = SessionService()
message_service = MessageService()

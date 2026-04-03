import uuid
from datetime import datetime
from typing import List, Optional
from app.core.database.connection import Database, get_db


class SessionModel:
    def __init__(self, db: Database = None):
        self.db = db or get_db()
    
    def create(self, title: str = None) -> dict:
        session_id = str(uuid.uuid4())
        now = datetime.now().isoformat()
        
        self.db.execute_insert(
            "INSERT INTO sessions (id, title, created_at, updated_at) VALUES (?, ?, ?, ?)",
            (session_id, title or "新对话", now, now)
        )
        
        return self.get_by_id(session_id)
    
    def get_by_id(self, session_id: str) -> Optional[dict]:
        results = self.db.execute(
            "SELECT * FROM sessions WHERE id = ?",
            (session_id,)
        )
        return results[0] if results else None
    
    def get_all(self, limit: int = 50, offset: int = 0) -> List[dict]:
        return self.db.execute(
            "SELECT * FROM sessions ORDER BY updated_at DESC LIMIT ? OFFSET ?",
            (limit, offset)
        )
    
    def update(self, session_id: str, title: str = None) -> Optional[dict]:
        now = datetime.now().isoformat()
        
        if title:
            self.db.execute_update(
                "UPDATE sessions SET title = ?, updated_at = ? WHERE id = ?",
                (title, now, session_id)
            )
        else:
            self.db.execute_update(
                "UPDATE sessions SET updated_at = ? WHERE id = ?",
                (now, session_id)
            )
        
        return self.get_by_id(session_id)
    
    def delete(self, session_id: str) -> bool:
        self.db.execute_update("DELETE FROM messages WHERE session_id = ?", (session_id,))
        affected = self.db.execute_update("DELETE FROM sessions WHERE id = ?", (session_id,))
        return affected > 0
    
    def count(self) -> int:
        results = self.db.execute("SELECT COUNT(*) as count FROM sessions")
        return results[0]["count"] if results else 0


class MessageModel:
    def __init__(self, db: Database = None):
        self.db = db or get_db()
    
    def create(
        self,
        session_id: str,
        role: str,
        content: str,
        sql_query: str = None,
        query_result: str = None
    ) -> dict:
        message_id = str(uuid.uuid4())
        now = datetime.now().isoformat()
        
        self.db.execute_insert(
            """INSERT INTO messages 
               (id, session_id, role, content, sql_query, query_result, created_at) 
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (message_id, session_id, role, content, sql_query, query_result, now)
        )
        
        SessionModel(self.db).update(session_id)
        
        return self.get_by_id(message_id)
    
    def get_by_id(self, message_id: str) -> Optional[dict]:
        results = self.db.execute(
            "SELECT * FROM messages WHERE id = ?",
            (message_id,)
        )
        return results[0] if results else None
    
    def get_by_session(self, session_id: str, limit: int = 100) -> List[dict]:
        return self.db.execute(
            "SELECT * FROM messages WHERE session_id = ? ORDER BY created_at ASC LIMIT ?",
            (session_id, limit)
        )
    
    def delete_by_session(self, session_id: str) -> int:
        return self.db.execute_update(
            "DELETE FROM messages WHERE session_id = ?",
            (session_id,)
        )
    
    def count_by_session(self, session_id: str) -> int:
        results = self.db.execute(
            "SELECT COUNT(*) as count FROM messages WHERE session_id = ?",
            (session_id,)
        )
        return results[0]["count"] if results else 0


session_model = SessionModel()
message_model = MessageModel()

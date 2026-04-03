from typing import List, Dict, Any, Optional
from app.core.database import message_model


class ConversationMemory:
    def __init__(self, max_history: int = 10):
        self.max_history = max_history
    
    def get_history(self, session_id: str) -> List[Dict[str, str]]:
        messages = message_model.get_by_session(session_id, limit=self.max_history)
        
        history = []
        for m in messages:
            history.append({
                "role": m['role'],
                "content": m['content']
            })
        
        return history
    
    def format_history_for_llm(self, session_id: str) -> List[Dict[str, str]]:
        history = self.get_history(session_id)
        
        formatted = []
        for msg in history:
            formatted.append({
                "role": msg['role'],
                "content": msg['content']
            })
        
        return formatted
    
    def get_context_window(self, session_id: str, max_tokens: int = 4000) -> List[Dict[str, str]]:
        messages = message_model.get_by_session(session_id, limit=self.max_history)
        
        formatted = []
        total_length = 0
        
        for m in reversed(messages):
            content_length = len(m['content'])
            if total_length + content_length > max_tokens:
                break
            
            formatted.insert(0, {
                "role": m['role'],
                "content": m['content']
            })
            total_length += content_length
        
        return formatted
    
    def build_context_string(self, session_id: str) -> str:
        history = self.get_history(session_id)
        
        if not history:
            return ""
        
        context_parts = []
        for msg in history:
            role = "用户" if msg['role'] == 'user' else "助手"
            context_parts.append(f"{role}: {msg['content']}")
        
        return "\n".join(context_parts)


conversation_memory = ConversationMemory()


def get_conversation_memory() -> ConversationMemory:
    return conversation_memory

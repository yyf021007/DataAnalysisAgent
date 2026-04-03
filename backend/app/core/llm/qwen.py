import os
from typing import List, Dict, Any, Optional, Iterator
from openai import OpenAI
from app.config import settings


class Qwen3LLM:
    _instance: Optional['Qwen3LLM'] = None
    _client: Optional[OpenAI] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._client is None:
            api_key = settings.DASHSCOPE_API_KEY
            if not api_key or api_key == "your_dashscope_api_key_here":
                raise ValueError("DASHSCOPE_API_KEY not configured in .env file")
            
            self._client = OpenAI(
                api_key=api_key,
                base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
            )
    
    @property
    def client(self) -> OpenAI:
        return self._client
    
    def chat(
        self,
        messages: List[Dict[str, str]],
        model: str = "qwen3-max",
        temperature: float = 0.7,
        stream: bool = False,
        tools: List[Dict] = None,
        tool_choice: str = "auto",
        response_format: Dict = None,
    ) -> Any:
        kwargs = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "stream": stream,
        }
        
        if tools:
            kwargs["tools"] = tools
            kwargs["tool_choice"] = tool_choice
        
        if response_format:
            kwargs["response_format"] = response_format
        
        return self._client.chat.completions.create(**kwargs)
    
    def chat_stream(
        self,
        messages: List[Dict[str, str]],
        model: str = "qwen3-max",
        temperature: float = 0.7,
        tools: List[Dict] = None,
        tool_choice: str = "auto",
    ) -> Iterator[Any]:
        return self.chat(
            messages=messages,
            model=model,
            temperature=temperature,
            stream=True,
            tools=tools,
            tool_choice=tool_choice,
        )
    
    def simple_chat(
        self,
        user_message: str,
        system_message: str = None,
        model: str = "qwen3-max",
        temperature: float = 0.7,
    ) -> str:
        messages = []
        if system_message:
            messages.append({"role": "system", "content": system_message})
        messages.append({"role": "user", "content": user_message})
        
        response = self.chat(messages=messages, model=model, temperature=temperature)
        return response.choices[0].message.content
    
    @classmethod
    def get_instance(cls) -> 'Qwen3LLM':
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance


llm = Qwen3LLM()


def get_llm() -> Qwen3LLM:
    return llm

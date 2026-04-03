import os
import json
from openai import OpenAI

os.environ["DASHSCOPE_API_KEY"] = "sk-67d5e13e5ae74a09bb0daf2281f0330e"

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)


def test_basic_invoke():
    print("=" * 60)
    print("[Test 1] Basic Invoke - 基础调用测试")
    print("=" * 60)
    
    response = client.chat.completions.create(
        model="qwen3-max",
        messages=[
            {"role": "system", "content": "你是一个有帮助的助手。"},
            {"role": "user", "content": "你好，请用一句话介绍你自己。"}
        ],
        temperature=0.7,
    )
    
    print(f"\n[Response Type] {type(response)}")
    print(f"\n[Response Object]")
    print(f"  - id: {response.id}")
    print(f"  - model: {response.model}")
    print(f"  - created: {response.created}")
    print(f"  - object: {response.object}")
    
    print(f"\n[Choices]")
    for i, choice in enumerate(response.choices):
        print(f"  Choice {i}:")
        print(f"    - index: {choice.index}")
        print(f"    - finish_reason: {choice.finish_reason}")
        print(f"    - message.role: {choice.message.role}")
        print(f"    - message.content: {choice.message.content[:100]}...")
    
    print(f"\n[Usage]")
    if response.usage:
        print(f"  - prompt_tokens: {response.usage.prompt_tokens}")
        print(f"  - completion_tokens: {response.usage.completion_tokens}")
        print(f"  - total_tokens: {response.usage.total_tokens}")
    
    print(f"\n[Full Response JSON]")
    print(json.dumps(response.model_dump(), indent=2, ensure_ascii=False))


def test_streaming():
    print("\n" + "=" * 60)
    print("[Test 2] Streaming - 流式输出测试")
    print("=" * 60)
    
    stream = client.chat.completions.create(
        model="qwen3-max",
        messages=[
            {"role": "user", "content": "请写一首关于春天的短诗，不超过4行。"}
        ],
        temperature=0.7,
        stream=True,
    )
    
    print("\n[Streaming Output]")
    print("-" * 40)
    
    chunk_count = 0
    full_content = ""
    
    for chunk in stream:
        chunk_count += 1
        if chunk.choices and chunk.choices[0].delta.content:
            content = chunk.choices[0].delta.content
            print(content, end="", flush=True)
            full_content += content
    
    print("\n" + "-" * 40)
    print(f"\n[Total Chunks] {chunk_count}")
    print(f"[Full Content Length] {len(full_content)}")


def test_streaming_with_details():
    print("\n" + "=" * 60)
    print("[Test 3] Streaming with Details - 流式输出详细字段测试")
    print("=" * 60)
    
    stream = client.chat.completions.create(
        model="qwen3-max",
        messages=[
            {"role": "user", "content": "说一个数字"}
        ],
        temperature=0.7,
        stream=True,
        stream_options={"include_usage": True},
    )
    
    print("\n[Chunk Details (First 5 chunks)]")
    
    for i, chunk in enumerate(stream):
        if i < 5:
            print(f"\n--- Chunk {i + 1} ---")
            print(f"  id: {chunk.id}")
            print(f"  model: {chunk.model}")
            print(f"  object: {chunk.object}")
            print(f"  created: {chunk.created}")
            
            if chunk.choices:
                choice = chunk.choices[0]
                print(f"  choice.index: {choice.index}")
                print(f"  choice.finish_reason: {choice.finish_reason}")
                if choice.delta:
                    print(f"  choice.delta.role: {choice.delta.role}")
                    print(f"  choice.delta.content: '{choice.delta.content}'")
                    print(f"  choice.delta.tool_calls: {choice.delta.tool_calls}")
            
            if chunk.usage:
                print(f"  usage.prompt_tokens: {chunk.usage.prompt_tokens}")
                print(f"  usage.completion_tokens: {chunk.usage.completion_tokens}")
                print(f"  usage.total_tokens: {chunk.usage.total_tokens}")


def test_function_calling():
    print("\n" + "=" * 60)
    print("[Test 4] Function Calling - 函数调用测试")
    print("=" * 60)
    
    tools = [
        {
            "type": "function",
            "function": {
                "name": "get_weather",
                "description": "获取指定城市的天气信息",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "city": {
                            "type": "string",
                            "description": "城市名称，如：北京、上海"
                        }
                    },
                    "required": ["city"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "calculate",
                "description": "计算数学表达式",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "expression": {
                            "type": "string",
                            "description": "数学表达式，如：1+1, 2*3"
                        }
                    },
                    "required": ["expression"]
                }
            }
        }
    ]
    
    response = client.chat.completions.create(
        model="qwen3-max",
        messages=[
            {"role": "user", "content": "北京今天天气怎么样？"}
        ],
        tools=tools,
        tool_choice="auto",
        temperature=0.7,
    )
    
    print(f"\n[Response Content] {response.choices[0].message.content}")
    
    if response.choices[0].message.tool_calls:
        print(f"\n[Tool Calls]")
        for i, tool_call in enumerate(response.choices[0].message.tool_calls):
            print(f"\n  Tool Call {i + 1}:")
            print(f"    - id: {tool_call.id}")
            print(f"    - type: {tool_call.type}")
            print(f"    - function.name: {tool_call.function.name}")
            print(f"    - function.arguments: {tool_call.function.arguments}")
    else:
        print("\n[No Tool Calls in Response]")
    
    print(f"\n[Finish Reason] {response.choices[0].finish_reason}")
    
    print(f"\n[Full Response JSON]")
    print(json.dumps(response.model_dump(), indent=2, ensure_ascii=False))


def test_function_calling_streaming():
    print("\n" + "=" * 60)
    print("[Test 5] Function Calling Streaming - 函数调用流式测试")
    print("=" * 60)
    
    tools = [
        {
            "type": "function",
            "function": {
                "name": "search_product",
                "description": "搜索产品信息",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "product_name": {
                            "type": "string",
                            "description": "产品名称"
                        }
                    },
                    "required": ["product_name"]
                }
            }
        }
    ]
    
    stream = client.chat.completions.create(
        model="qwen3-max",
        messages=[
            {"role": "user", "content": "帮我查一下iPhone的价格"}
        ],
        tools=tools,
        tool_choice="auto",
        temperature=0.7,
        stream=True,
    )
    
    print("\n[Streaming Tool Call Chunks]")
    
    tool_calls_map = {}
    
    for chunk in stream:
        if chunk.choices and chunk.choices[0].delta.tool_calls:
            for tc_chunk in chunk.choices[0].delta.tool_calls:
                idx = tc_chunk.index
                if idx not in tool_calls_map:
                    tool_calls_map[idx] = {
                        "id": "",
                        "type": "",
                        "function": {"name": "", "arguments": ""}
                    }
                
                if tc_chunk.id:
                    tool_calls_map[idx]["id"] = tc_chunk.id
                    print(f"\n  [Chunk] Tool Call ID: {tc_chunk.id}, Index: {idx}")
                
                if tc_chunk.type:
                    tool_calls_map[idx]["type"] = tc_chunk.type
                
                if tc_chunk.function:
                    if tc_chunk.function.name:
                        tool_calls_map[idx]["function"]["name"] = tc_chunk.function.name
                        print(f"  [Chunk] Function Name: {tc_chunk.function.name}")
                    if tc_chunk.function.arguments:
                        tool_calls_map[idx]["function"]["arguments"] += tc_chunk.function.arguments
                        print(f"  [Chunk] Arguments Chunk: {tc_chunk.function.arguments}")
        
        if chunk.choices and chunk.choices[0].delta.content:
            print(f"  [Content Chunk] '{chunk.choices[0].delta.content}'")
    
    print(f"\n[Accumulated Tool Calls]")
    for idx, tc in tool_calls_map.items():
        print(f"\n  Tool Call {idx}:")
        print(f"    - id: {tc['id']}")
        print(f"    - type: {tc['type']}")
        print(f"    - function.name: {tc['function']['name']}")
        print(f"    - function.arguments: {tc['function']['arguments']}")


def test_model_response_format():
    print("\n" + "=" * 60)
    print("[Test 6] Model Response Format - 响应格式完整测试")
    print("=" * 60)
    
    response = client.chat.completions.create(
        model="qwen3-max",
        messages=[
            {"role": "user", "content": "返回JSON格式：{\"name\": \"test\", \"value\": 123}"}
        ],
        temperature=0.7,
        response_format={"type": "json_object"},
    )
    
    print(f"\n[Response Content]")
    print(response.choices[0].message.content)
    
    print(f"\n[Response Format Test - JSON Object]")
    try:
        parsed = json.loads(response.choices[0].message.content)
        print(f"  Parsed JSON: {parsed}")
    except:
        print("  Content is not valid JSON")


def main():
    print("\n" + "#" * 60)
    print("# Qwen3-max API Test Suite (OpenAI SDK)")
    print("# Model: qwen3-max")
    print("# Base URL: https://dashscope.aliyuncs.com/compatible-mode/v1")
    print("#" * 60)
    
    try:
        test_basic_invoke()
        test_streaming()
        test_streaming_with_details()
        test_function_calling()
        test_function_calling_streaming()
        test_model_response_format()
        
        print("\n" + "=" * 60)
        print("[All Tests Completed Successfully!]")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n[Error] {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

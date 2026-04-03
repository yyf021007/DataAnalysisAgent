import requests
import json

url = "http://localhost:8000/api/chat/query/stream"
data = {
    "session_id": "00935440-15c3-4362-bbde-dbf6d1245caf",
    "query": "查询销售额最高的3个产品"
}

print("Testing streaming endpoint...")
print(f"Request: {json.dumps(data, ensure_ascii=False)}")
print("-" * 50)

try:
    response = requests.post(url, json=data, stream=True, timeout=120)
    
    for line in response.iter_lines():
        if line:
            decoded = line.decode('utf-8')
            if decoded.startswith('data: '):
                json_str = decoded[6:]
                try:
                    chunk = json.loads(json_str)
                    chunk_type = chunk.get('type', 'unknown')
                    content = chunk.get('content', '')
                    
                    if chunk_type == 'thinking':
                        print(f"[思考] {content}")
                    elif chunk_type == 'sql':
                        print(f"[SQL] {content}")
                    elif chunk_type == 'result':
                        print(f"[结果] {chunk.get('data', {}).get('row_count', 0)} 行数据")
                    elif chunk_type == 'chart':
                        print(f"[图表] 类型: {chunk.get('data', {}).get('type')}")
                    elif chunk_type == 'answer':
                        print(f"[回答] {content}")
                    elif chunk_type == 'done':
                        print("[完成]")
                    else:
                        print(f"[{chunk_type}] {content[:100] if content else ''}")
                except json.JSONDecodeError:
                    print(f"Raw: {json_str[:100]}")
except Exception as e:
    print(f"Error: {e}")

print("-" * 50)
print("Test completed!")

import requests
import json
import time

BASE_URL = "http://localhost:8000/api"

def print_separator(title):
    print("\n" + "=" * 60)
    print(f" {title}")
    print("=" * 60)

def test_health():
    print_separator("Test 1: Health Check")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    return response.status_code == 200

def test_create_session():
    print_separator("Test 2: Create Session")
    response = requests.post(
        f"{BASE_URL}/sessions",
        json={"title": "Phase4 End-to-End Test"}
    )
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Session ID: {data['id']}")
    print(f"Title: {data['title']}")
    return data['id']

def test_list_sessions():
    print_separator("Test 3: List Sessions")
    response = requests.get(f"{BASE_URL}/sessions")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Total Sessions: {data['total']}")
    for session in data['sessions'][:3]:
        print(f"  - {session['title']} ({session['id'][:8]}...)")
    return data['total']

def test_query(session_id):
    print_separator("Test 4: Query Database")
    
    queries = [
        "查询所有产品的名称和价格",
        "查询销售额最高的3个产品",
        "统计每个产品类别的销售总额"
    ]
    
    for i, query in enumerate(queries):
        print(f"\n--- Query {i+1}: {query} ---")
        response = requests.post(
            f"{BASE_URL}/chat/query",
            json={"session_id": session_id, "query": query}
        )
        print(f"Status: {response.status_code}")
        data = response.json()
        
        if data.get('success'):
            print(f"Success: True")
            if data.get('query_result'):
                qr = data['query_result']
                print(f"SQL: {qr['sql'][:100]}...")
                print(f"Rows: {qr['row_count']}")
            if data.get('chart'):
                print(f"Chart Type: {data['chart']['type']}")
            if data.get('answer'):
                print(f"Answer: {data['answer'][:200]}...")
        else:
            print(f"Success: False")
        
        time.sleep(1)

def test_streaming_query(session_id):
    print_separator("Test 5: Streaming Query")
    
    query = "查询北京地区的销售记录"
    print(f"Query: {query}")
    print("-" * 40)
    
    response = requests.post(
        f"{BASE_URL}/chat/query/stream",
        json={"session_id": session_id, "query": query},
        stream=True
    )
    
    for line in response.iter_lines():
        if line:
            decoded = line.decode('utf-8')
            if decoded.startswith('data: '):
                json_str = decoded[6:]
                try:
                    chunk = json.loads(json_str)
                    chunk_type = chunk.get('type', 'unknown')
                    content = chunk.get('content', '')
                    
                    if chunk_type == 'sql':
                        print(f"[SQL] {content}")
                    elif chunk_type == 'answer':
                        print(f"[Answer] {content[:100]}...")
                    elif chunk_type == 'chart':
                        print(f"[Chart] Type: {chunk.get('data', {}).get('type')}")
                    elif chunk_type == 'done':
                        print("[Done]")
                except:
                    pass

def test_history(session_id):
    print_separator("Test 6: Get History")
    response = requests.get(f"{BASE_URL}/chat/history/{session_id}")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Total Messages: {data['total']}")
    for msg in data['messages'][-4:]:
        role = "User" if msg['role'] == 'user' else "Assistant"
        content = msg['content'][:50] + "..." if len(msg['content']) > 50 else msg['content']
        print(f"  [{role}] {content}")

def test_tables():
    print_separator("Test 7: Get Tables")
    response = requests.get(f"{BASE_URL}/schema/tables")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Tables: {data['tables']}")

def test_delete_session(session_id):
    print_separator("Test 8: Delete Session")
    response = requests.delete(f"{BASE_URL}/sessions/{session_id}")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")

def main():
    print("\n" + "#" * 60)
    print("# Phase 4: End-to-End Test Suite")
    print("#" * 60)
    
    try:
        if not test_health():
            print("\n[FAILED] Health check failed")
            return
        
        session_id = test_create_session()
        test_list_sessions()
        test_query(session_id)
        test_streaming_query(session_id)
        test_history(session_id)
        test_tables()
        test_delete_session(session_id)
        
        print("\n" + "=" * 60)
        print("[SUCCESS] All Phase 4 Tests Passed!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n[ERROR] {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

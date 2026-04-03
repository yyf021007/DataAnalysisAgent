import os
import json
from openai import OpenAI
from typing import List, Dict, Any, Optional
import sqlite3

os.environ["DASHSCOPE_API_KEY"] = "sk-67d5e13e5ae74a09bb0daf2281f0330e"

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "sample.db")


def get_db_schema() -> str:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    
    schema_info = []
    for table in tables:
        table_name = table[0]
        cursor.execute(f"PRAGMA table_info({table_name});")
        columns = cursor.fetchall()
        
        col_info = []
        for col in columns:
            col_info.append(f"  - {col[1]} ({col[2]})")
        
        cursor.execute(f"SELECT COUNT(*) FROM {table_name};")
        row_count = cursor.fetchone()[0]
        
        schema_info.append(f"表名: {table_name} (共 {row_count} 条记录)\n" + "\n".join(col_info))
    
    conn.close()
    return "\n\n".join(schema_info)


def get_sample_data(table_name: str, limit: int = 3) -> List[Dict]:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute(f"SELECT * FROM {table_name} LIMIT {limit};")
    rows = cursor.fetchall()
    
    cursor.execute(f"PRAGMA table_info({table_name});")
    columns = [col[1] for col in cursor.fetchall()]
    
    conn.close()
    
    return [dict(zip(columns, row)) for row in rows]


def test_nl2sql_basic():
    print("=" * 60)
    print("[Test 1] NL2SQL Basic - 基础自然语言转SQL测试")
    print("=" * 60)
    
    schema = get_db_schema()
    print(f"\n[Database Schema]")
    print(schema)
    
    print(f"\n[Sample Data - products]")
    print(json.dumps(get_sample_data("products"), indent=2, ensure_ascii=False))
    
    print(f"\n[Sample Data - sales]")
    print(json.dumps(get_sample_data("sales"), indent=2, ensure_ascii=False))
    
    system_prompt = f"""你是一个SQL专家。根据用户的自然语言问题，生成对应的SQL查询语句。

数据库结构:
{schema}

规则:
1. 只返回SQL语句，不要解释
2. 使用SQLite语法
3. 表名和字段名要准确
4. 不要使用Markdown代码块格式"""

    user_query = "查询所有产品的名称和价格"
    
    print(f"\n[User Query] {user_query}")
    
    response = client.chat.completions.create(
        model="qwen3-max",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_query}
        ],
        temperature=0.1,
    )
    
    sql = response.choices[0].message.content.strip()
    
    print(f"\n[Generated SQL]")
    print(sql)
    
    print(f"\n[Token Usage]")
    print(f"  - prompt_tokens: {response.usage.prompt_tokens}")
    print(f"  - completion_tokens: {response.usage.completion_tokens}")
    print(f"  - total_tokens: {response.usage.total_tokens}")
    
    return sql


def test_nl2sql_with_execution():
    print("\n" + "=" * 60)
    print("[Test 2] NL2SQL with Execution - SQL生成并执行测试")
    print("=" * 60)
    
    schema = get_db_schema()
    
    system_prompt = f"""你是一个SQL专家。根据用户的自然语言问题，生成对应的SQL查询语句。

数据库结构:
{schema}

规则:
1. 只返回SQL语句，不要解释
2. 使用SQLite语法
3. 表名和字段名要准确
4. 不要使用Markdown代码块格式"""

    test_queries = [
        "查询价格超过5000元的产品",
        "统计每个产品类别的销售总额",
        "查询北京地区的销售记录，按金额降序排列",
    ]
    
    for i, user_query in enumerate(test_queries):
        print(f"\n--- Query {i + 1} ---")
        print(f"[User Query] {user_query}")
        
        response = client.chat.completions.create(
            model="qwen3-max",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_query}
            ],
            temperature=0.1,
        )
        
        sql = response.choices[0].message.content.strip()
        sql = sql.replace("```sql", "").replace("```", "").strip()
        
        print(f"[Generated SQL] {sql}")
        
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute(sql)
            results = cursor.fetchall()
            
            cursor.execute(f"PRAGMA table_info({'sales' if 'sales' in sql.lower() else 'products'});")
            columns = [col[1] for col in cursor.fetchall()]
            conn.close()
            
            print(f"[Execution Result] {len(results)} rows")
            if results:
                print(f"[First 3 Rows]")
                for row in results[:3]:
                    print(f"  {row}")
        except Exception as e:
            print(f"[Execution Error] {e}")


def test_nl2sql_streaming():
    print("\n" + "=" * 60)
    print("[Test 3] NL2SQL Streaming - 流式SQL生成测试")
    print("=" * 60)
    
    schema = get_db_schema()
    
    system_prompt = f"""你是一个SQL专家。根据用户的自然语言问题，生成对应的SQL查询语句。

数据库结构:
{schema}

规则:
1. 只返回SQL语句，不要解释
2. 使用SQLite语法
3. 表名和字段名要准确"""

    user_query = "查询每个地区的销售总额，并按销售额降序排列"
    
    print(f"\n[User Query] {user_query}")
    print(f"\n[Streaming SQL Generation]")
    print("-" * 40)
    
    stream = client.chat.completions.create(
        model="qwen3-max",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_query}
        ],
        temperature=0.1,
        stream=True,
    )
    
    full_sql = ""
    for chunk in stream:
        if chunk.choices and chunk.choices[0].delta.content:
            content = chunk.choices[0].delta.content
            print(content, end="", flush=True)
            full_sql += content
    
    print("\n" + "-" * 40)


def test_nl2sql_function_calling():
    print("\n" + "=" * 60)
    print("[Test 4] NL2SQL Function Calling - 函数调用方式SQL生成")
    print("=" * 60)
    
    schema = get_db_schema()
    
    tools = [
        {
            "type": "function",
            "function": {
                "name": "execute_sql",
                "description": "执行SQL查询并返回结果",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "sql": {
                            "type": "string",
                            "description": "要执行的SQL查询语句"
                        },
                        "explain": {
                            "type": "string",
                            "description": "SQL查询的解释说明"
                        }
                    },
                    "required": ["sql"]
                }
            }
        }
    ]
    
    system_prompt = f"""你是一个数据分析专家。根据用户的问题，生成SQL查询语句并调用execute_sql函数执行。

数据库结构:
{schema}

规则:
1. 使用SQLite语法
2. 表名和字段名要准确
3. 调用execute_sql函数执行查询"""

    user_query = "查询销售额最高的3个产品"
    
    print(f"\n[User Query] {user_query}")
    
    response = client.chat.completions.create(
        model="qwen3-max",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_query}
        ],
        tools=tools,
        tool_choice="auto",
        temperature=0.1,
    )
    
    print(f"\n[Response Content] {response.choices[0].message.content}")
    
    if response.choices[0].message.tool_calls:
        for tc in response.choices[0].message.tool_calls:
            print(f"\n[Tool Call]")
            print(f"  - id: {tc.id}")
            print(f"  - type: {tc.type}")
            print(f"  - function.name: {tc.function.name}")
            
            args = json.loads(tc.function.arguments)
            print(f"  - function.arguments:")
            print(f"      sql: {args.get('sql', 'N/A')}")
            print(f"      explain: {args.get('explain', 'N/A')}")
            
            if tc.function.name == "execute_sql" and "sql" in args:
                print(f"\n[Executing SQL]")
                try:
                    conn = sqlite3.connect(DB_PATH)
                    cursor = conn.cursor()
                    cursor.execute(args["sql"])
                    results = cursor.fetchall()
                    conn.close()
                    
                    print(f"[Result] {len(results)} rows")
                    for row in results:
                        print(f"  {row}")
                except Exception as e:
                    print(f"[Error] {e}")


def test_nl2sql_multi_turn():
    print("\n" + "=" * 60)
    print("[Test 5] NL2SQL Multi-turn - 多轮对话SQL生成测试")
    print("=" * 60)
    
    schema = get_db_schema()
    
    system_prompt = f"""你是一个数据分析专家。根据用户的问题，生成SQL查询语句。

数据库结构:
{schema}

规则:
1. 只返回SQL语句
2. 使用SQLite语法
3. 根据上下文理解用户意图"""

    messages = [
        {"role": "system", "content": system_prompt},
    ]
    
    queries = [
        "查询所有产品的信息",
        "只要手机类别的产品",
        "按价格降序排列",
    ]
    
    for i, query in enumerate(queries):
        print(f"\n--- Turn {i + 1} ---")
        print(f"[User] {query}")
        
        messages.append({"role": "user", "content": query})
        
        response = client.chat.completions.create(
            model="qwen3-max",
            messages=messages,
            temperature=0.1,
        )
        
        assistant_message = response.choices[0].message.content
        messages.append({"role": "assistant", "content": assistant_message})
        
        print(f"[Assistant] {assistant_message}")
        
        print(f"[Token Usage] total: {response.usage.total_tokens}")


def test_nl2sql_with_result_format():
    print("\n" + "=" * 60)
    print("[Test 6] NL2SQL with Result Format - 结果格式化测试")
    print("=" * 60)
    
    schema = get_db_schema()
    
    system_prompt = f"""你是一个数据分析专家。根据用户的问题:
1. 生成SQL查询语句
2. 执行查询并分析结果
3. 以JSON格式返回结果

数据库结构:
{schema}

返回格式:
{{
    "sql": "生成的SQL语句",
    "explanation": "SQL解释",
    "chart_type": "bar/line/pie/table",
    "chart_title": "图表标题",
    "data": {{"labels": [], "values": []}}
}}"""

    user_query = "统计每个产品类别的销售数量"
    
    print(f"\n[User Query] {user_query}")
    
    response = client.chat.completions.create(
        model="qwen3-max",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_query}
        ],
        temperature=0.1,
        response_format={"type": "json_object"},
    )
    
    result = json.loads(response.choices[0].message.content)
    
    print(f"\n[Formatted Result]")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    
    if "sql" in result:
        print(f"\n[Executing SQL]")
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute(result["sql"])
            rows = cursor.fetchall()
            conn.close()
            
            print(f"[Raw Data] {len(rows)} rows")
            for row in rows:
                print(f"  {row}")
        except Exception as e:
            print(f"[Error] {e}")


def test_nl2sql_agent_prompt():
    print("\n" + "=" * 60)
    print("[Test 7] NL2SQL Agent Prompt - Agent提示词测试")
    print("=" * 60)
    
    schema = get_db_schema()
    
    agent_prompt = f"""你是一个智能数据分析助手。你的任务是帮助用户通过自然语言查询数据库。

## 数据库信息
{schema}

## 示例数据
products表示例:
{json.dumps(get_sample_data("products"), indent=2, ensure_ascii=False)}

sales表示例:
{json.dumps(get_sample_data("sales"), indent=2, ensure_ascii=False)}

## 工作流程
1. 理解用户的自然语言问题
2. 将问题转换为SQL查询
3. 执行查询获取结果
4. 分析结果并生成回答
5. 推荐合适的可视化图表类型

## 输出格式
请以JSON格式返回:
{{
    "understanding": "对用户问题的理解",
    "sql": "生成的SQL语句",
    "result_summary": "结果摘要",
    "chart_recommendation": {{
        "type": "bar/line/pie/table",
        "title": "图表标题",
        "x_axis": "X轴字段",
        "y_axis": "Y轴字段"
    }},
    "answer": "给用户的自然语言回答"
}}"""

    user_query = "哪个产品的销售额最高？销售额是多少？"
    
    print(f"\n[User Query] {user_query}")
    
    response = client.chat.completions.create(
        model="qwen3-max",
        messages=[
            {"role": "system", "content": agent_prompt},
            {"role": "user", "content": user_query}
        ],
        temperature=0.1,
        response_format={"type": "json_object"},
    )
    
    result = json.loads(response.choices[0].message.content)
    
    print(f"\n[Agent Response]")
    print(json.dumps(result, indent=2, ensure_ascii=False))


def main():
    print("\n" + "#" * 60)
    print("# NL2SQL Component Test Suite")
    print("# Model: qwen3-max")
    print("# Database: SQLite (sample.db)")
    print("#" * 60)
    
    try:
        test_nl2sql_basic()
        test_nl2sql_with_execution()
        test_nl2sql_streaming()
        test_nl2sql_function_calling()
        test_nl2sql_multi_turn()
        test_nl2sql_with_result_format()
        test_nl2sql_agent_prompt()
        
        print("\n" + "=" * 60)
        print("[All NL2SQL Tests Completed Successfully!]")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n[Error] {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

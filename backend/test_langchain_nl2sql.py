import os
import json
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import SQLDatabaseToolkit
from langchain_openai import ChatOpenAI

os.environ["DASHSCOPE_API_KEY"] = "sk-67d5e13e5ae74a09bb0daf2281f0330e"

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "sample.db")


def test_sql_database():
    print("=" * 60)
    print("[Test 1] SQLDatabase - 数据库连接测试")
    print("=" * 60)
    
    db = SQLDatabase.from_uri(f"sqlite:///{DB_PATH}")
    
    print(f"\n[Database Info]")
    print(f"  - Dialect: {db.dialect}")
    print(f"  - Available tables: {db.get_usable_table_names()}")
    
    print(f"\n[Sample Query - products]")
    result = db.run("SELECT * FROM products LIMIT 3;")
    print(result)
    
    print(f"\n[Table Schema - products]")
    schema = db.get_table_info(["products"])
    print(schema)
    
    return db


def test_sql_toolkit():
    print("\n" + "=" * 60)
    print("[Test 2] SQLDatabaseToolkit - 工具包测试")
    print("=" * 60)
    
    db = SQLDatabase.from_uri(f"sqlite:///{DB_PATH}")
    
    llm = ChatOpenAI(
        api_key=os.getenv("DASHSCOPE_API_KEY"),
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        model="qwen3-max",
        temperature=0.1,
    )
    
    toolkit = SQLDatabaseToolkit(db=db, llm=llm)
    tools = toolkit.get_tools()
    
    print(f"\n[Available Tools]")
    for tool in tools:
        print(f"\n  {tool.name}:")
        print(f"    {tool.description[:100]}...")
    
    return toolkit, tools


def test_tool_directly():
    print("\n" + "=" * 60)
    print("[Test 3] Tool Direct Call - 工具直接调用测试")
    print("=" * 60)
    
    db = SQLDatabase.from_uri(f"sqlite:///{DB_PATH}")
    
    llm = ChatOpenAI(
        api_key=os.getenv("DASHSCOPE_API_KEY"),
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        model="qwen3-max",
        temperature=0.1,
    )
    
    toolkit = SQLDatabaseToolkit(db=db, llm=llm)
    tools = toolkit.get_tools()
    
    tools_dict = {tool.name: tool for tool in tools}
    
    print(f"\n[Tool: sql_db_list_tables]")
    result = tools_dict["sql_db_list_tables"].invoke("")
    print(f"  Result: {result}")
    
    print(f"\n[Tool: sql_db_schema]")
    result = tools_dict["sql_db_schema"].invoke("products, sales")
    print(f"  Result:\n{result[:500]}...")
    
    print(f"\n[Tool: sql_db_query_checker]")
    test_sql = "SELECT name, price FROM products WHERE price > 5000"
    result = tools_dict["sql_db_query_checker"].invoke(test_sql)
    print(f"  Input SQL: {test_sql}")
    print(f"  Checked SQL: {result}")
    
    print(f"\n[Tool: sql_db_query]")
    result = tools_dict["sql_db_query"].invoke("SELECT name, price FROM products WHERE price > 5000 LIMIT 3")
    print(f"  Result: {result}")


def test_create_sql_agent():
    print("\n" + "=" * 60)
    print("[Test 4] create_sql_agent - SQL Agent 测试")
    print("=" * 60)
    
    from langchain_community.agent_toolkits import create_sql_agent
    
    db = SQLDatabase.from_uri(f"sqlite:///{DB_PATH}")
    
    llm = ChatOpenAI(
        api_key=os.getenv("DASHSCOPE_API_KEY"),
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        model="qwen3-max",
        temperature=0.1,
    )
    
    agent_executor = create_sql_agent(
        llm=llm,
        db=db,
        agent_type="openai-tools",
        verbose=True,
        handle_parsing_errors=True,
    )
    
    question = "查询销售额最高的3个产品"
    
    print(f"\n[Question] {question}")
    print(f"\n[Agent Execution]")
    print("-" * 40)
    
    result = agent_executor.invoke({"input": question})
    
    print("-" * 40)
    print(f"\n[Final Answer] {result.get('output', 'N/A')}")


def test_sql_agent_streaming():
    print("\n" + "=" * 60)
    print("[Test 5] SQL Agent Streaming - 流式输出测试")
    print("=" * 60)
    
    from langchain_community.agent_toolkits import create_sql_agent
    
    db = SQLDatabase.from_uri(f"sqlite:///{DB_PATH}")
    
    llm = ChatOpenAI(
        api_key=os.getenv("DASHSCOPE_API_KEY"),
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        model="qwen3-max",
        temperature=0.1,
        streaming=True,
    )
    
    agent_executor = create_sql_agent(
        llm=llm,
        db=db,
        agent_type="openai-tools",
        verbose=False,
    )
    
    question = "统计每个产品类别的销售总额"
    
    print(f"\n[Question] {question}")
    print(f"\n[Streaming Output]")
    print("-" * 40)
    
    for chunk in agent_executor.stream({"input": question}):
        if "actions" in chunk:
            for action in chunk["actions"]:
                print(f"[Action] {action.tool}: {action.tool_input}")
        elif "steps" in chunk:
            for step in chunk["steps"]:
                print(f"[Step Result] {step.observation[:200]}...")
        elif "output" in chunk:
            print(f"\n[Final Output] {chunk['output']}")


def test_custom_sql_agent():
    print("\n" + "=" * 60)
    print("[Test 6] Custom SQL Agent - 自定义SQL Agent测试")
    print("=" * 60)
    
    db = SQLDatabase.from_uri(f"sqlite:///{DB_PATH}")
    
    llm = ChatOpenAI(
        api_key=os.getenv("DASHSCOPE_API_KEY"),
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        model="qwen3-max",
        temperature=0.1,
    )
    
    toolkit = SQLDatabaseToolkit(db=db, llm=llm)
    tools = toolkit.get_tools()
    
    from langchain_core.prompts import ChatPromptTemplate
    from langchain.agents import AgentExecutor, create_tool_calling_agent
    
    system_prompt = """你是一个专业的数据分析助手，帮助用户通过自然语言查询数据库。

数据库类型: {dialect}
可用表: {table_names}

工作流程:
1. 首先使用 sql_db_list_tables 查看可用表
2. 使用 sql_db_schema 获取相关表的结构
3. 使用 sql_db_query_checker 检查SQL语法
4. 使用 sql_db_query 执行查询
5. 分析结果并给出回答

重要规则:
- 只执行SELECT查询，不要执行DML操作
- 始终限制返回结果数量
- 仔细检查SQL语法"""

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", "{input}"),
        ("placeholder", "{agent_scratchpad}"),
    ])
    
    agent = create_tool_calling_agent(llm, tools, prompt)
    agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)
    
    question = "哪个地区的销售额最高？"
    
    print(f"\n[Question] {question}")
    print(f"\n[Agent Execution]")
    print("-" * 40)
    
    result = agent_executor.invoke({
        "input": question,
        "dialect": db.dialect,
        "table_names": ", ".join(db.get_usable_table_names()),
    })
    
    print("-" * 40)
    print(f"\n[Final Answer] {result.get('output', 'N/A')}")


def main():
    print("\n" + "#" * 60)
    print("# LangChain NL2SQL Component Test Suite")
    print("# Model: qwen3-max")
    print("# Database: SQLite (sample.db)")
    print("#" * 60)
    
    try:
        test_sql_database()
        test_sql_toolkit()
        test_tool_directly()
        test_create_sql_agent()
        test_sql_agent_streaming()
        test_custom_sql_agent()
        
        print("\n" + "=" * 60)
        print("[All LangChain NL2SQL Tests Completed Successfully!]")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n[Error] {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

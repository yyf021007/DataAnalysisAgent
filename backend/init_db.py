import sqlite3
import os
from datetime import datetime, timedelta
import random

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "sample.db")


def create_tables(conn):
    cursor = conn.cursor()
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sessions (
        id TEXT PRIMARY KEY,
        title TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS messages (
        id TEXT PRIMARY KEY,
        session_id TEXT NOT NULL,
        role TEXT NOT NULL,
        content TEXT NOT NULL,
        sql_query TEXT,
        query_result TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (session_id) REFERENCES sessions(id)
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        category TEXT NOT NULL,
        price REAL NOT NULL,
        stock INTEGER NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sales (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id INTEGER NOT NULL,
        product_name TEXT NOT NULL,
        category TEXT NOT NULL,
        quantity INTEGER NOT NULL,
        amount REAL NOT NULL,
        region TEXT NOT NULL,
        sale_date DATE NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (product_id) REFERENCES products(id)
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS employees (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        department TEXT NOT NULL,
        position TEXT NOT NULL,
        salary REAL NOT NULL,
        hire_date DATE NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    conn.commit()
    print("[OK] 数据表创建成功")


def insert_sample_data(conn):
    cursor = conn.cursor()
    
    products = [
        ("iPhone 15 Pro", "手机", 8999, 150),
        ("iPhone 15", "手机", 6999, 200),
        ("MacBook Pro 14", "电脑", 14999, 80),
        ("MacBook Air", "电脑", 8999, 120),
        ("iPad Pro", "平板", 7999, 100),
        ("iPad Air", "平板", 4799, 150),
        ("AirPods Pro", "配件", 1899, 300),
        ("Apple Watch", "配件", 2999, 180),
        ("Magic Keyboard", "配件", 999, 200),
        ("Magic Mouse", "配件", 699, 250),
    ]
    
    cursor.execute("SELECT COUNT(*) FROM products")
    if cursor.fetchone()[0] == 0:
        cursor.executemany(
            "INSERT INTO products (name, category, price, stock) VALUES (?, ?, ?, ?)",
            products
        )
        print("[OK] 产品数据插入成功")
    
    regions = ["北京", "上海", "广州", "深圳", "杭州", "成都", "武汉", "南京"]
    base_date = datetime(2024, 1, 1)
    
    cursor.execute("SELECT COUNT(*) FROM sales")
    if cursor.fetchone()[0] == 0:
        sales_data = []
        for i in range(100):
            product = random.choice(products)
            quantity = random.randint(1, 10)
            amount = product[2] * quantity
            region = random.choice(regions)
            sale_date = (base_date + timedelta(days=random.randint(0, 90))).strftime("%Y-%m-%d")
            sales_data.append((
                products.index(product) + 1,
                product[0],
                product[1],
                quantity,
                amount,
                region,
                sale_date
            ))
        
        cursor.executemany(
            "INSERT INTO sales (product_id, product_name, category, quantity, amount, region, sale_date) VALUES (?, ?, ?, ?, ?, ?, ?)",
            sales_data
        )
        print("[OK] 销售数据插入成功")
    
    employees = [
        ("张三", "技术部", "高级工程师", 25000, "2022-03-15"),
        ("李四", "技术部", "工程师", 18000, "2023-01-10"),
        ("王五", "技术部", "技术总监", 45000, "2020-06-01"),
        ("赵六", "销售部", "销售经理", 22000, "2021-08-20"),
        ("钱七", "销售部", "销售代表", 12000, "2023-05-15"),
        ("孙八", "市场部", "市场经理", 28000, "2021-03-10"),
        ("周九", "市场部", "市场专员", 15000, "2023-07-01"),
        ("吴十", "人事部", "HR经理", 20000, "2020-09-15"),
        ("郑十一", "人事部", "HR专员", 13000, "2023-02-20"),
        ("王十二", "财务部", "财务经理", 30000, "2019-11-01"),
    ]
    
    cursor.execute("SELECT COUNT(*) FROM employees")
    if cursor.fetchone()[0] == 0:
        cursor.executemany(
            "INSERT INTO employees (name, department, position, salary, hire_date) VALUES (?, ?, ?, ?, ?)",
            employees
        )
        print("[OK] 员工数据插入成功")
    
    conn.commit()


def main():
    print(f"[INFO] 初始化数据库: {DB_PATH}")
    
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    
    conn = sqlite3.connect(DB_PATH)
    
    try:
        create_tables(conn)
        insert_sample_data(conn)
        print("\n[SUCCESS] 数据库初始化完成!")
        
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM products")
        print(f"   - 产品数量: {cursor.fetchone()[0]}")
        cursor.execute("SELECT COUNT(*) FROM sales")
        print(f"   - 销售记录: {cursor.fetchone()[0]}")
        cursor.execute("SELECT COUNT(*) FROM employees")
        print(f"   - 员工数量: {cursor.fetchone()[0]}")
        
    finally:
        conn.close()


if __name__ == "__main__":
    main()

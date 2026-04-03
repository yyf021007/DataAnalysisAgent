import sqlite3
import os
from typing import List, Dict, Any, Optional, Tuple
from contextlib import contextmanager
from app.config import settings


class Database:
    def __init__(self, db_path: str = None):
        self.db_path = db_path or settings.database_path
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
    
    @contextmanager
    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()
    
    def execute(self, sql: str, params: tuple = None) -> List[Dict]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            if params:
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)
            
            columns = [description[0] for description in cursor.description] if cursor.description else []
            rows = cursor.fetchall()
            
            return [dict(zip(columns, row)) for row in rows]
    
    def execute_insert(self, sql: str, params: tuple = None) -> str:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            if params:
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)
            conn.commit()
            return cursor.lastrowid
    
    def execute_update(self, sql: str, params: tuple = None) -> int:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            if params:
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)
            conn.commit()
            return cursor.rowcount
    
    def get_table_schema(self, table_name: str) -> Dict:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(f"PRAGMA table_info({table_name});")
            columns = cursor.fetchall()
            
            cursor.execute(f"SELECT COUNT(*) FROM {table_name};")
            count = cursor.fetchone()[0]
            
            return {
                "table_name": table_name,
                "columns": [dict(col) for col in columns],
                "row_count": count
            }
    
    def get_all_tables(self) -> List[str]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
            return [row[0] for row in cursor.fetchall()]
    
    def get_schema_info(self) -> str:
        tables = self.get_all_tables()
        schema_parts = []
        
        for table in tables:
            schema = self.get_table_schema(table)
            col_info = [f"  - {col['name']} ({col['type']})" for col in schema['columns']]
            schema_parts.append(f"表名: {table} (共 {schema['row_count']} 条记录)\n" + "\n".join(col_info))
        
        return "\n\n".join(schema_parts)
    
    def get_sample_data(self, table_name: str, limit: int = 3) -> List[Dict]:
        return self.execute(f"SELECT * FROM {table_name} LIMIT {limit};")
    
    def run_sql_query(self, sql: str) -> Tuple[List[Dict], List[str]]:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(sql)
                
                columns = [description[0] for description in cursor.description] if cursor.description else []
                rows = cursor.fetchall()
                
                result = [dict(zip(columns, row)) for row in rows]
                return result, columns
        except Exception as e:
            raise ValueError(f"SQL执行错误: {str(e)}")


db = Database()


def get_db() -> Database:
    return db

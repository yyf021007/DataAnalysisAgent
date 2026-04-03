import json
import re
from typing import List, Dict, Any, Optional, Tuple, Iterator
from app.core.llm import get_llm
from app.core.database import get_db
from app.core.agent.prompts import (
    SQL_AGENT_SYSTEM_PROMPT,
    SQL_GENERATION_PROMPT,
    SQL_CHECK_PROMPT,
    CHART_TYPE_PROMPT,
)
from app.schemas import ChartData, ChartDataset, ChartType, QueryResult


class SQLAgent:
    def __init__(self):
        self.llm = get_llm()
        self.db = get_db()
    
    def get_schema_info(self) -> str:
        return self.db.get_schema_info()
    
    def get_business_tables(self) -> List[str]:
        all_tables = self.db.get_all_tables()
        exclude_tables = ['sessions', 'messages', 'sqlite_sequence']
        return [t for t in all_tables if t not in exclude_tables]
    
    def generate_sql(self, question: str) -> str:
        schema_info = self.get_schema_info()
        
        response = self.llm.simple_chat(
            user_message=SQL_GENERATION_PROMPT.format(
                schema_info=schema_info,
                question=question
            ),
            temperature=0.1,
        )
        
        sql = response.strip()
        sql = re.sub(r'^```sql\s*', '', sql)
        sql = re.sub(r'^```\s*', '', sql)
        sql = re.sub(r'\s*```$', '', sql)
        
        return sql.strip()
    
    def check_sql(self, sql: str) -> str:
        schema_info = self.get_schema_info()
        
        response = self.llm.simple_chat(
            user_message=SQL_CHECK_PROMPT.format(
                sql=sql,
                schema_info=schema_info
            ),
            temperature=0.1,
        )
        
        checked_sql = response.strip()
        checked_sql = re.sub(r'^```sql\s*', '', checked_sql)
        checked_sql = re.sub(r'^```\s*', '', checked_sql)
        checked_sql = re.sub(r'\s*```$', '', checked_sql)
        
        return checked_sql.strip()
    
    def execute_sql(self, sql: str) -> Tuple[List[Dict], List[str]]:
        return self.db.run_sql_query(sql)
    
    def recommend_chart_type(self, columns: List[str], sample_data: List[Dict]) -> str:
        response = self.llm.simple_chat(
            user_message=CHART_TYPE_PROMPT.format(
                columns=columns,
                sample_data=str(sample_data[:5])
            ),
            temperature=0.1,
        )
        
        chart_type = response.strip().lower()
        if chart_type not in ['bar', 'line', 'pie', 'table']:
            chart_type = 'table'
        
        return chart_type
    
    def build_chart_data(
        self,
        columns: List[str],
        rows: List[Dict],
        chart_type: str,
        title: str = "查询结果"
    ) -> ChartData:
        if chart_type == 'table' or len(columns) < 2:
            return ChartData(
                type=ChartType.TABLE,
                title=title,
                labels=columns,
                datasets=[ChartDataset(
                    label="data",
                    data=[list(row.values()) for row in rows]
                )]
            )
        
        x_col = columns[0]
        y_col = columns[1] if len(columns) > 1 else columns[0]
        
        labels = [str(row.get(x_col, '')) for row in rows]
        data_values = []
        for row in rows:
            val = row.get(y_col, 0)
            if isinstance(val, (int, float)):
                data_values.append(val)
            else:
                data_values.append(0)
        
        return ChartData(
            type=ChartType(chart_type),
            title=title,
            labels=labels,
            datasets=[ChartDataset(
                label=y_col,
                data=data_values,
                backgroundColor=self._get_chart_colors(len(labels))
            )]
        )
    
    def _get_chart_colors(self, count: int) -> List[str]:
        colors = [
            '#3b82f6', '#ef4444', '#10b981', '#f59e0b', '#8b5cf6',
            '#ec4899', '#06b6d4', '#84cc16', '#f97316', '#6366f1'
        ]
        return colors[:count] if count <= len(colors) else colors * (count // len(colors) + 1)
    
    def query(
        self,
        question: str,
        session_history: List[Dict] = None
    ) -> Dict[str, Any]:
        schema_info = self.get_schema_info()
        
        messages = []
        messages.append({
            "role": "system",
            "content": SQL_AGENT_SYSTEM_PROMPT.format(schema_info=schema_info)
        })
        
        if session_history:
            messages.extend(session_history)
        
        messages.append({"role": "user", "content": question})
        
        response = self.llm.chat(
            messages=messages,
            temperature=0.1,
            response_format={"type": "json_object"}
        )
        
        result = json.loads(response.choices[0].message.content)
        
        sql = result.get('sql', '')
        if sql:
            try:
                sql = self.check_sql(sql)
                rows, columns = self.execute_sql(sql)
                
                chart_type = result.get('chart_recommendation', {}).get('type', 'table')
                if chart_type == 'table':
                    chart_type = self.recommend_chart_type(columns, rows)
                
                chart_title = result.get('chart_recommendation', {}).get('title', '查询结果')
                chart_data = self.build_chart_data(columns, rows, chart_type, chart_title)
                
                result['query_result'] = {
                    'sql': sql,
                    'explanation': result.get('explanation', ''),
                    'columns': columns,
                    'rows': rows,
                    'row_count': len(rows)
                }
                result['chart'] = chart_data.model_dump()
                
            except Exception as e:
                result['error'] = str(e)
                result['query_result'] = None
                result['chart'] = None
        
        result['token_usage'] = {
            'prompt_tokens': response.usage.prompt_tokens,
            'completion_tokens': response.usage.completion_tokens,
            'total_tokens': response.usage.total_tokens
        }
        
        return result
    
    def query_stream(
        self,
        question: str,
        session_history: List[Dict] = None
    ) -> Iterator[Dict[str, Any]]:
        yield {"type": "thinking", "content": "正在分析问题..."}
        
        schema_info = self.get_schema_info()
        
        yield {"type": "schema", "content": "已加载数据库结构"}
        
        yield {"type": "thinking", "content": "正在生成SQL查询..."}
        
        sql = self.generate_sql(question)
        yield {"type": "sql", "content": sql}
        
        yield {"type": "thinking", "content": "正在检查SQL语法..."}
        
        checked_sql = self.check_sql(sql)
        if checked_sql != sql:
            yield {"type": "sql_corrected", "content": checked_sql}
            sql = checked_sql
        
        yield {"type": "thinking", "content": "正在执行查询..."}
        
        try:
            rows, columns = self.execute_sql(sql)
            
            yield {
                "type": "result",
                "data": {
                    "columns": columns,
                    "rows": rows[:50],
                    "row_count": len(rows)
                }
            }
            
            chart_type = self.recommend_chart_type(columns, rows)
            chart_title = "查询结果"
            chart_data = self.build_chart_data(columns, rows, chart_type, chart_title)
            
            yield {"type": "chart", "data": chart_data.model_dump()}
            
            yield {"type": "thinking", "content": "正在生成回答..."}
            
            answer_prompt = f"""根据查询结果回答用户问题。

用户问题: {question}

SQL查询: {sql}

查询结果: {rows[:10]}

请用简洁的自然语言回答用户问题。"""
            
            answer = self.llm.simple_chat(
                user_message=answer_prompt,
                temperature=0.7
            )
            
            yield {"type": "answer", "content": answer}
            
        except Exception as e:
            yield {"type": "error", "content": str(e)}
        
        yield {"type": "done"}


sql_agent = SQLAgent()


def get_sql_agent() -> SQLAgent:
    return sql_agent

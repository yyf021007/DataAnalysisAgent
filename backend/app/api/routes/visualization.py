from fastapi import APIRouter
from app.core.database import get_db
from app.schemas import ChartData, ChartDataset

router = APIRouter()


@router.get("/tables", summary="获取数据库表列表")
async def get_tables():
    db = get_db()
    tables = db.get_all_tables()
    
    exclude_tables = ['sessions', 'messages', 'sqlite_sequence']
    business_tables = [t for t in tables if t not in exclude_tables]
    
    return {
        "tables": business_tables,
        "total": len(business_tables)
    }


@router.get("/schema/{table_name}", summary="获取表结构")
async def get_table_schema(table_name: str):
    db = get_db()
    schema = db.get_table_schema(table_name)
    
    return {
        "table_name": schema['table_name'],
        "columns": schema['columns'],
        "row_count": schema['row_count']
    }


@router.get("/sample/{table_name}", summary="获取表示例数据")
async def get_sample_data(table_name: str, limit: int = 5):
    db = get_db()
    data = db.get_sample_data(table_name, limit=limit)
    
    return {
        "table_name": table_name,
        "data": data,
        "count": len(data)
    }

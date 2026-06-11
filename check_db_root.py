from database import engine
from sqlalchemy import inspect
import models # Ensure models are loaded

inspector = inspect(engine)
tables = inspector.get_table_names()
print(f"Tables found: {tables}")

for table_name in tables:
    columns = inspector.get_columns(table_name)
    print(f"\nTable: {table_name}")
    for column in columns:
        print(f"  - {column['name']} ({column['type']})")

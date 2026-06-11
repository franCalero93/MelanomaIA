
import sqlite3

def check_schemas():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    for table in ['users', 'cases', 'images', 'inference_results', 'reports', 'datos']:
        cursor.execute(f"SELECT sql FROM sqlite_master WHERE type='table' AND name='{table}';")
        row = cursor.fetchone()
        if row:
            print(f"--- {table} ---")
            print(row[0])
    conn.close()

if __name__ == "__main__":
    check_schemas()

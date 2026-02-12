import psycopg2
import sys
import os

# Try 1: Set env var
os.environ["PGCLIENTENCODING"] = "utf-8"
print("Setting PGCLIENTENCODING=utf-8")

print("Testing connection to 'postgres' database (default)...")

try:
    conn = psycopg2.connect(
        dbname="postgres",
        user="postgres",
        password="postgres", # Default, might be wrong
        host="localhost",
        port="5432"
    )
    print("Connection to 'postgres' successful!")
    conn.close()
except Exception as e:
    print(f"Connection to 'postgres' failed: {e}")

print("-" * 20)

print("Testing connection to 'melanoma_ai' database...")
try:
    conn = psycopg2.connect(
        dbname="melanoma_ai",
        user="postgres",
        password="postgres",
        host="localhost",
        port="5432"
    )
    print("Connection to 'melanoma_ai' successful!")
    conn.close()
except Exception as e:
    print(f"Connection to 'melanoma_ai' failed: {e}")
    # Check if encoding error persist
    import traceback
    # traceback.print_exc() 

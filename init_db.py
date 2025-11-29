import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
import os

def run_sql_file(cursor, filename):
    print(f"Running {filename}...")
    with open(filename, 'r', encoding='utf-8') as f:
        sql = f.read()
        try:
            cursor.execute(sql)
        except Exception as e:
            print(f"Error executing file {filename}: {e}")

def init_db():
    try:
        # 1. Connect to default 'postgres' DB to create Role and Target DB
        print("Connecting as postgres (superuser) to 'postgres' DB...")
        conn = psycopg2.connect(
            host="localhost",
            user="postgres",
            password="password", # Adjust if needed
            port="5432",
            dbname="postgres"
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        
        # Create Role
        run_sql_file(cursor, "sql/DDL_Carteira_Digital.sql")
        
        # Terminate connections and Drop DB if exists to ensure clean slate
        cursor.execute("SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname = 'wallet_homolog'")
        cursor.execute("DROP DATABASE IF EXISTS wallet_homolog")
        
        print("Creating database wallet_homolog...")
        cursor.execute("CREATE DATABASE wallet_homolog OWNER wallet_api_homolog")
        
        conn.close()

        # 2. Connect to NEW 'wallet_homolog' DB as SUPERUSER to grant permissions
        print("Connecting as postgres (superuser) to 'wallet_homolog' DB...")
        conn = psycopg2.connect(
            host="localhost",
            user="postgres",
            password="password",
            port="5432",
            dbname="wallet_homolog"
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()

        # Grant permissions on public schema
        print("Granting schema permissions...")
        cursor.execute("GRANT ALL ON SCHEMA public TO wallet_api_homolog")
        
        conn.close()

        # 3. Connect as the APP USER to create tables
        print("Connecting as wallet_api_homolog to 'wallet_homolog' DB...")
        conn = psycopg2.connect(
            host="localhost",
            user="wallet_api_homolog",
            password="api123",
            port="5432",
            dbname="wallet_homolog"
        )
        conn.autocommit = True
        cursor = conn.cursor()
        
        # Run DDL_Tabelas.sql
        run_sql_file(cursor, "sql/DDL_Tabelas.sql")
        
        conn.close()
        print("Tables created successfully.")
        
    except Exception as e:
        print(f"Failed to initialize database: {e}")
        print("Please run the SQL scripts manually or check your Postgres credentials.")

if __name__ == "__main__":
    init_db()

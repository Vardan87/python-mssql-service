import os
from fastapi import FastAPI, HTTPException
from dotenv import load_dotenv
import pyodbc

# Load environment variables from the .env file
load_dotenv()

app = FastAPI(title="Python MSSQL Data Service")

def get_db_connection():
    """Establishes and returns a connection to the SQL Server database."""
    try:
        # Constructing the connection string dynamically
        connection_string = (
            f"DRIVER={{ODBC Driver 17 for SQL Server}};"
            f"SERVER={os.getenv('DB_SERVER')};"
            f"DATABASE={os.getenv('DB_NAME')};"
            f"UID={os.getenv('DB_USER')};"
            f"PWD={os.getenv('DB_PASSWORD')};"
            f"Connection Timeout=30;"
        )
        return pyodbc.connect(connection_string)
    except Exception as e:
        # Logging structural connection issues safely
        print(f"Database Connection Error: {e}")
        raise HTTPException(status_code=500, detail="Database connection failed.")

@app.get("/")
def read_root():
    return {"message": "Welcome to the Python MSSQL Service API"}

@app.get("/health")
def health_check():
    """Verifies the service status and checks database reachability."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        # Run a featherlight check to evaluate DB liveness
        cursor.execute("SELECT 1")
        cursor.fetchone()
        cursor.close()
        conn.close()
        return {"status": "healthy", "database": "connected"}
    except Exception:
        raise HTTPException(status_code=503, detail="Service unhealthy: Database unreachable")

@app.get("/data")
def fetch_sample_data():
    """Example endpoint to fetch data from a table."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Replace 'YourTableName' with an actual table in your DB
        cursor.execute("SELECT TOP 5 * FROM YourTableName")
        
        # Format rows cleanly into a dictionary structure
        columns = [column[0] for column in cursor.description]
        results = [dict(zip(columns, row)) for row in cursor.fetchall()]
        
        cursor.close()
        conn.close()
        return {"count": len(results), "data": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
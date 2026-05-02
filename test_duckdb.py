import duckdb
import os

try:
    conn = duckdb.connect()
    conn.execute("INSTALL delta; LOAD delta;")
    # Try local path
    path = "lakehouse-delta/silver/users"
    print(f"Checking local path: {path}")
    res = conn.execute(f"SELECT * FROM delta_scan('{path}') LIMIT 1").fetchall()
    print(f"Local success: {res}")
except Exception as e:
    print(f"Local failed: {e}")

try:
    conn.execute("INSTALL httpfs; LOAD httpfs;")
    conn.execute("SET s3_endpoint='localhost:9000';")
    conn.execute("SET s3_access_key_id='admin';")
    conn.execute("SET s3_secret_access_key='password123';")
    conn.execute("SET s3_use_ssl=false;")
    conn.execute("SET s3_url_style='path';")
    conn.execute("SET s3_region='us-east-1';")
    # conn.execute("SET s3_allow_http=true;") # This is not always available/needed if use_ssl=false
    
    s3_path = "s3://lakehouse-delta/silver/users"
    print(f"Checking S3 path: {s3_path}")
    res = conn.execute(f"SELECT * FROM delta_scan('{s3_path}') LIMIT 1").fetchall()
    print(f"S3 success: {res}")
except Exception as e:
    print(f"S3 failed: {e}")

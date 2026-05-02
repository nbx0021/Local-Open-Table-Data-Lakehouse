import os
import json
from pyspark.sql.types import StructType, StructField, StringType, DoubleType
from src.ingestion.raw_to_delta import ingest_to_silver

def test_ingest_json(spark, temp_dir):
    raw_dir = os.path.join(temp_dir, "raw")
    delta_dir = os.path.join(temp_dir, "delta")
    os.makedirs(raw_dir)
    
    # Create sample raw data
    raw_file = os.path.join(raw_dir, "data.json")
    with open(raw_file, "w") as f:
        f.write(json.dumps({"id": "1", "value": "A"}) + "\n")
        f.write(json.dumps({"id": "2", "value": "B"}) + "\n")
        
    ingest_to_silver(spark, raw_file, delta_dir, "json")
    
    # Verify delta
    df = spark.read.format("delta").load(delta_dir)
    assert df.count() == 2
    assert "ingested_at" in df.columns

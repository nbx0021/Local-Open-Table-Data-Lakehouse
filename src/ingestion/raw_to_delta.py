import os
import argparse
from typing import Optional
from pyspark.sql import SparkSession
from pyspark.sql.types import StructType, StructField, StringType, DoubleType
from pyspark.sql.functions import current_timestamp
from delta import configure_spark_with_delta_pip
from src.utils.logger import get_logger

logger = get_logger(__name__)

def create_spark_session(app_name: str = "LakehouseIngestion") -> SparkSession:
    """Creates a Spark session configured for Delta Lake."""
    builder = SparkSession.builder.appName(app_name) \
        .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension") \
        .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog") \
        .config("spark.executor.memory", "2g") \
        .config("spark.driver.memory", "2g")
    
    logger.info(f"Creating Spark Session: {app_name}")
    return configure_spark_with_delta_pip(builder).getOrCreate()

def ingest_to_silver(
    spark: SparkSession, 
    source_path: str, 
    target_path: str, 
    format: str = "json",
    schema: Optional[StructType] = None
) -> None:
    """Reads raw local data and writes to local Delta format."""
    logger.info(f"Ingesting {source_path} to {target_path} (format: {format})")
    
    try:
        if format == "csv":
            reader = spark.read.format(format).option("header", "true")
            if schema:
                reader = reader.schema(schema)
            df = reader.load(source_path)
        else:
            reader = spark.read.format(format)
            if schema:
                reader = reader.schema(schema)
            df = reader.load(source_path)
        
        # Data quality checks
        row_count = df.count()
        if row_count == 0:
            logger.warning(f"No data found in {source_path}. Skipping.")
            return
            
        logger.debug(f"Read {row_count} rows from {source_path}")
        
        # Basic transformation
        df = df.withColumn("ingested_at", current_timestamp())
        
        # Write to Delta
        df.write.format("delta").mode("overwrite").save(target_path)
        logger.info(f"Successfully saved Delta table to {target_path}")
        
    except Exception as e:
        logger.error(f"Failed to ingest {source_path}: {e}")
        raise

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ingest raw data to Delta Lake.")
    parser.add_argument("--raw-dir", type=str, default="lakehouse-raw", help="Raw data directory")
    parser.add_argument("--delta-dir", type=str, default="lakehouse-delta/silver", help="Delta output directory")
    args = parser.parse_args()

    spark = create_spark_session()
    
    try:
        # explicit schemas here for better robustness
        order_schema = StructType([
            StructField("order_id", StringType(), True),
            StructField("user_id", StringType(), True),
            StructField("total_amount", DoubleType(), True),
            StructField("order_timestamp", StringType(), True),
            StructField("status", StringType(), True)
        ])
        
        ingest_to_silver(spark, f"{args.raw_dir}/users.json", f"{args.delta_dir}/users", "json")
        ingest_to_silver(spark, f"{args.raw_dir}/orders.csv", f"{args.delta_dir}/orders", "csv", schema=order_schema)
        ingest_to_silver(spark, f"{args.raw_dir}/clickstream.json", f"{args.delta_dir}/clickstream", "json")
        
    finally:
        logger.info("Stopping Spark Session")
        spark.stop()
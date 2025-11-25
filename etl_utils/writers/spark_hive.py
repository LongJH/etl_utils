"""
Spark Hive Writer - Write data to Hive tables using Spark SQL.
"""

import pandas as pd
from typing import Any, Dict
from .base import BaseWriter
try:
    from etl_utils.logger import setup_logger
except ImportError:
    from logger import setup_logger

logger = setup_logger("etl_utils.writers.spark_hive")


class SparkHiveWriter(BaseWriter):
    """
    Writer for Hive tables using Spark SQL.
    
    Requires: PySpark with Hive support
    
    Config parameters:
    - table: Hive table name (e.g., 'db.table_name')
    - mode: Write mode - 'overwrite', 'append', 'ignore', 'error' (default: 'overwrite')
    - partition_by: Optional list of column names to partition by
    
    SparkSession must be available in context.
    """
    
    TYPE = "spark-hive"
    
    def write(self, df: pd.DataFrame, config: Dict[str, Any]):
        """
        Write DataFrame to Hive using Spark.
        
        Args:
            df: DataFrame to write
            config: Configuration dict with 'table' and optional 'mode'
        """
        table = config.get('table')
        mode = config.get('mode', 'overwrite')
        partition_by = config.get('partition_by', [])
        
        if not table:
            raise ValueError("'table' must be specified for spark-hive writer")
        
        logger.info(f"Writing to Hive table: {table} (mode: {mode})")
        
        try:
            from pyspark.sql import SparkSession
            
            # Get or create Spark session with Hive support
            spark = SparkSession.builder \
                .enableHiveSupport() \
                .getOrCreate()
            
            # Convert pandas DataFrame to Spark DataFrame
            spark_df = spark.createDataFrame(df)
            
            # Write to Hive
            writer = spark_df.write.mode(mode)
            
            # Add partitioning if specified
            if partition_by:
                logger.info(f"Partitioning by: {partition_by}")
                writer = writer.partitionBy(*partition_by)
            
            # Save as Hive table
            writer.saveAsTable(table)
            
            logger.info(f"Wrote {len(df)} rows to Hive table '{table}'")
            
        except ImportError as e:
            raise ImportError(
                "Spark Hive writer requires 'pyspark'. "
                "Install with: pip install pyspark"
            ) from e
        except Exception as e:
            logger.error(f"Failed to write to Hive: {e}")
            raise

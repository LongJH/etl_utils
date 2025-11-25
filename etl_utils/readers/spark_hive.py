"""
Spark Hive Reader - Read data from Hive tables using Spark SQL.
"""

import pandas as pd
from typing import Any, Dict
from .base import BaseReader
try:
    from etl_utils.logger import setup_logger
except ImportError:
    from logger import setup_logger

logger = setup_logger("etl_utils.readers.spark_hive")


class SparkHiveReader(BaseReader):
    """
    Reader for Hive tables using Spark SQL.
    
    Requires: PySpark with Hive support
    
    Config parameters:
    - table: Hive table name (e.g., 'db.table_name')
    - query: HQL query string (alternative to table)
    - limit: Optional row limit for testing
    
    Note: Either 'table' or 'query' must be specified.
    SparkSession must be available in context.
    """
    
    TYPE = "spark-hive"
    
    def read(self, config: Dict[str, Any]) -> pd.DataFrame:
        """
        Read from Hive using Spark SQL.
        
        Args:
            config: Configuration dict with 'table' or 'query'
            
        Returns:
            DataFrame (pandas)
        """
        table = config.get('table')
        query = config.get('query')
        limit = config.get('limit')
        
        if not table and not query:
            raise ValueError("Either 'table' or 'query' must be specified for spark-hive reader")
        
        try:
            from pyspark.sql import SparkSession
            
            # Get or create Spark session
            spark = SparkSession.builder \
                .enableHiveSupport() \
                .getOrCreate()
            
            # Build query
            if query:
                logger.info(f"Executing HQL query: {query[:100]}...")
                sql_query = query
            else:
                logger.info(f"Reading Hive table: {table}")
                sql_query = f"SELECT * FROM {table}"
            
            # Add limit if specified
            if limit:
                sql_query = f"{sql_query} LIMIT {limit}"
                logger.info(f"Applying limit: {limit} rows")
            
            # Execute query
            spark_df = spark.sql(sql_query)
            
            # Convert to Pandas
            df = spark_df.toPandas()
            
            logger.info(f"Loaded {len(df)} rows, {len(df.columns)} columns from Hive")
            return df
            
        except ImportError as e:
            raise ImportError(
                "Spark Hive reader requires 'pyspark'. "
                "Install with: pip install pyspark"
            ) from e
        except Exception as e:
            logger.error(f"Failed to read from Hive: {e}")
            raise

"""
HDFS Parquet Writer - Write Parquet files to HDFS.
"""

import pandas as pd
from typing import Any, Dict
from .base import BaseWriter
try:
    from etl_utils.logger import setup_logger
except ImportError:
    from logger import setup_logger

logger = setup_logger("etl_utils.writers.hdfs_parquet")


class HDFSParquetWriter(BaseWriter):
    """
    Writer for Parquet files to HDFS.
    
    Requires: pyarrow with HDFS support
    
    Config parameters:
    - path: HDFS path for output Parquet
    - hdfs_host: HDFS namenode host (default: 'localhost')
    - hdfs_port: HDFS namenode port (default: 9000)
    - mode: 'overwrite' or 'append' (default: 'overwrite')
    """
    
    TYPE = "hdfs-parquet"
    
    def write(self, df: pd.DataFrame, config: Dict[str, Any]):
        """
        Write DataFrame to HDFS as Parquet.
        
        Args:
            df: DataFrame to write
            config: Configuration dict
        """
        path = config['path']
        hdfs_host = config.get('hdfs_host', 'localhost')
        hdfs_port = config.get('hdfs_port', 9000)
        mode = config.get('mode', 'overwrite')
        
        logger.info(f"Writing Parquet to HDFS: {hdfs_host}:{hdfs_port}{path} ({mode})")
        
        try:
            import pyarrow as pa
            import pyarrow.parquet as pq
            
            # Connect to HDFS
            fs = pa.hdfs.connect(host=hdfs_host, port=hdfs_port)
            
            # Convert to Arrow table
            table = pa.Table.from_pandas(df)
            
            # Write to HDFS
            pq.write_table(table, path, filesystem=fs)
            
            logger.info(f"Wrote {len(df)} rows to HDFS")
            
        except ImportError as e:
            raise ImportError(
                "HDFS Parquet writer requires 'pyarrow' with HDFS support. "
                "Install with: pip install pyarrow"
            ) from e
        except Exception as e:
            logger.error(f"Failed to write Parquet to HDFS: {e}")
            raise

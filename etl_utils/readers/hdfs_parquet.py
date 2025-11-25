"""
HDFS Parquet Reader - Read Parquet files from HDFS.
"""

import pandas as pd
from typing import Any, Dict
from .base import BaseReader
try:
    from etl_utils.logger import setup_logger
except ImportError:
    from logger import setup_logger

logger = setup_logger("etl_utils.readers.hdfs_parquet")


class HDFSParquetReader(BaseReader):
    """
    Reader for Parquet files stored in HDFS.
    
    Requires: pyarrow with HDFS support
    
    Config parameters:
    - path: HDFS path to Parquet file/directory
    - hdfs_host: HDFS namenode host (default: 'localhost')
    - hdfs_port: HDFS namenode port (default: 9000)
    """
    
    TYPE = "hdfs-parquet"
    
    def read(self, config: Dict[str, Any]) -> pd.DataFrame:
        """
        Read Parquet from HDFS.
        
        Args:
            config: Configuration dict with 'path', optional 'hdfs_host', 'hdfs_port'
            
        Returns:
            DataFrame
        """
        path = config['path']
        hdfs_host = config.get('hdfs_host', 'localhost')
        hdfs_port = config.get('hdfs_port', 9000)
        
        logger.info(f"Reading Parquet from HDFS: {hdfs_host}:{hdfs_port}{path}")
        
        try:
            import pyarrow.parquet as pq
            import pyarrow as pa
            
            # Connect to HDFS
            fs = pa.hdfs.connect(host=hdfs_host, port=hdfs_port)
            
            # Read Parquet file
            table = pq.read_table(path, filesystem=fs)
            df = table.to_pandas()
            
            logger.info(f"Loaded {len(df)} rows, {len(df.columns)} columns from HDFS")
            return df
            
        except ImportError as e:
            raise ImportError(
                "HDFS Parquet reader requires 'pyarrow' with HDFS support. "
                "Install with: pip install pyarrow"
            ) from e
        except Exception as e:
            logger.error(f"Failed to read Parquet from HDFS: {e}")
            raise

"""
HDFS CSV Writer - Write CSV files to HDFS.
"""

import pandas as pd
from typing import Any, Dict
from .base import BaseWriter
try:
    from etl_utils.logger import setup_logger
except ImportError:
    from logger import setup_logger

logger = setup_logger("etl_utils.writers.hdfs_csv")


class HDFSCSVWriter(BaseWriter):
    """
    Writer for CSV files to HDFS.
    
    Requires: hdfs3 or pyarrow with HDFS support
    
    Config parameters:
    - path: HDFS path for output CSV
    - hdfs_host: HDFS namenode host (default: 'localhost')
    - hdfs_port: HDFS namenode port (default: 9000)
    - mode: 'overwrite' or 'append' (default: 'overwrite')
    """
    
    TYPE = "hdfs-csv"
    
    def write(self, df: pd.DataFrame, config: Dict[str, Any]):
        """
        Write DataFrame to HDFS as CSV.
        
        Args:
            df: DataFrame to write
            config: Configuration dict
        """
        path = config['path']
        hdfs_host = config.get('hdfs_host', 'localhost')
        hdfs_port = config.get('hdfs_port', 9000)
        mode = config.get('mode', 'overwrite')
        
        logger.info(f"Writing CSV to HDFS: {hdfs_host}:{hdfs_port}{path} ({mode})")
        
        try:
            # Try using pyarrow first
            try:
                import pyarrow as pa
                import pyarrow.csv as csv
                
                fs = pa.hdfs.connect(host=hdfs_host, port=hdfs_port)
                
                # Convert to Arrow table
                table = pa.Table.from_pandas(df)
                
                # Write to HDFS
                with fs.open(path, 'wb') as f:
                    csv.write_csv(table, f)
                    
                logger.info(f"Wrote {len(df)} rows to HDFS")
                
            except ImportError:
                # Fallback to hdfs3
                from hdfs3 import HDFileSystem
                
                hdfs = HDFileSystem(host=hdfs_host, port=hdfs_port)
                
                write_mode = 'wb' if mode == 'overwrite' else 'ab'
                
                with hdfs.open(path, write_mode) as f:
                    df.to_csv(f, index=False, header=(mode=='overwrite'))
                
                logger.info(f"Wrote {len(df)} rows to HDFS")
                
        except ImportError as e:
            raise ImportError(
                "HDFS CSV writer requires either 'pyarrow' with HDFS support or 'hdfs3'. "
                "Install with: pip install pyarrow or pip install hdfs3"
            ) from e
        except Exception as e:
            logger.error(f"Failed to write to HDFS: {e}")
            raise

"""
HDFS CSV Reader - Read CSV files from HDFS.
"""

import pandas as pd
from typing import Any, Dict
from .base import BaseReader
try:
    from etl_utils.logger import setup_logger
except ImportError:
    from logger import setup_logger

logger = setup_logger("etl_utils.readers.hdfs_csv")


class HDFSCSVReader(BaseReader):
    """
    Reader for CSV files stored in HDFS.
    
    Requires: hdfs3 or pyarrow with HDFS support
    
    Config parameters:
    - path: HDFS path to CSV file
    - hdfs_host: HDFS namenode host (default: 'localhost')
    - hdfs_port: HDFS namenode port (default: 9000)
    - params: Optional pandas read_csv parameters
    """
    
    TYPE = "hdfs-csv"
    
    def read(self, config: Dict[str, Any]) -> pd.DataFrame:
        """
        Read CSV from HDFS.
        
        Args:
            config: Configuration dict with 'path', optional 'hdfs_host', 'hdfs_port'
            
        Returns:
            DataFrame
        """
        path = config['path']
        hdfs_host = config.get('hdfs_host', 'localhost')
        hdfs_port = config.get('hdfs_port', 9000)
        
        logger.info(f"Reading CSV from HDFS: {hdfs_host}:{hdfs_port}{path}")
        
        try:
            # Try using pyarrow.hdfs first
            try:
                import pyarrow as pa
                import pyarrow.csv as csv
                
                fs = pa.hdfs.connect(host=hdfs_host, port=hdfs_port)
                
                with fs.open(path, 'rb') as f:
                    table = csv.read_csv(f)
                    df = table.to_pandas()
                    
                logger.info(f"Loaded {len(df)} rows, {len(df.columns)} columns from HDFS")
                return df
                
            except ImportError:
                # Fallback to hdfs3
                from hdfs3 import HDFileSystem
                
                hdfs = HDFileSystem(host=hdfs_host, port=hdfs_port)
                
                csv_params = config.get('params', {})
                
                with hdfs.open(path, 'rb') as f:
                    df = pd.read_csv(f, **csv_params)
                
                logger.info(f"Loaded {len(df)} rows, {len(df.columns)} columns from HDFS")
                return df
                
        except ImportError as e:
            raise ImportError(
                "HDFS CSV reader requires either 'pyarrow' with HDFS support or 'hdfs3'. "
                "Install with: pip install pyarrow or pip install hdfs3"
            ) from e
        except Exception as e:
            logger.error(f"Failed to read from HDFS: {e}")
            raise

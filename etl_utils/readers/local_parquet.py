"""
Local Parquet Reader - Read Parquet files from local filesystem.
"""

from pathlib import Path
import pandas as pd
from typing import Any, Dict
from .base import BaseReader
try:
    from etl_utils.logger import setup_logger
except ImportError:
    from logger import setup_logger

logger = setup_logger("etl_utils.readers.local_parquet")


class LocalParquetReader(BaseReader):
    """
    Reader for local Parquet files using Pandas.
    """
    
    TYPE = "local-parquet"
    
    def read(self, config: Dict[str, Any]) -> pd.DataFrame:
        """
        Read local Parquet file.
        
        Args:
            config: Configuration dict with 'path'
                
        Returns:
            DataFrame
        """
        path = config['path']
        
        if not Path(path).exists():
            raise FileNotFoundError(f"Input file not found: {path}")
        
        logger.info(f"Reading Parquet from: {path}")
        df = pd.read_parquet(path)
        
        logger.info(f"Loaded {len(df)} rows, {len(df.columns)} columns")
        return df

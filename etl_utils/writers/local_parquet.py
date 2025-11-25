"""
Local Parquet Writer - Write Parquet files to local filesystem.
"""

from pathlib import Path
import pandas as pd
from typing import Any, Dict
from .base import BaseWriter
try:
    from etl_utils.logger import setup_logger
except ImportError:
    from logger import setup_logger

logger = setup_logger("etl_utils.writers.local_parquet")


class LocalParquetWriter(BaseWriter):
    """
    Writer for local Parquet files using Pandas.
    
    Supports write modes: overwrite, append
    """
    
    TYPE = "local-parquet"
    
    def write(self, df: pd.DataFrame, config: Dict[str, Any]):
        """
        Write DataFrame to local Parquet file.
        
        Args:
            df: DataFrame to write
            config: Configuration dict with:
                - path: File path
                - mode: (Optional) 'overwrite' or 'append', default: 'overwrite'
        """
        path = config['path']
        mode = config.get('mode', 'overwrite')
        
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        
        if mode == 'overwrite':
            logger.info(f"Writing Parquet to: {path} (overwrite)")
            df.to_parquet(path, index=False)
        elif mode == 'append':
            # Parquet append requires reading existing data first
            logger.info(f"Writing Parquet to: {path} (append)")
            if Path(path).exists():
                existing_df = pd.read_parquet(path)
                combined_df = pd.concat([existing_df, df], ignore_index=True)
                combined_df.to_parquet(path, index=False)
            else:
                df.to_parquet(path, index=False)
        else:
            raise ValueError(f"Unsupported write mode: {mode}")
        
        logger.info(f"Wrote {len(df)} rows to {path}")

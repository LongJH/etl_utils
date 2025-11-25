"""
Local CSV Writer - Write CSV files to local filesystem.
"""

from pathlib import Path
import pandas as pd
from typing import Any, Dict
from .base import BaseWriter
try:
    from etl_utils.logger import setup_logger
except ImportError:
    from logger import setup_logger

logger = setup_logger("etl_utils.writers.local_csv")


class LocalCSVWriter(BaseWriter):
    """
    Writer for local CSV files using Pandas.
    
    Supports write modes: overwrite, append
    """
    
    TYPE = "local-csv"
    
    def write(self, df: pd.DataFrame, config: Dict[str, Any]):
        """
        Write DataFrame to local CSV file.
        
        Args:
            df: DataFrame to write
            config: Configuration dict with:
                - path: File path
                - mode: (Optional) 'overwrite' or 'append', default: 'overwrite'
                - params: (Optional) Additional pandas to_csv parameters
        """
        path = config['path']
        mode = config.get('mode', 'overwrite')
        
        # Create parent directory if needed
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        
        # Handle write mode
        if mode == 'overwrite':
            logger.info(f"Writing CSV to: {path} (overwrite)")
            df.to_csv(path, index=False)
        elif mode == 'append':
            logger.info(f"Writing CSV to: {path} (append)")
            # Append mode: write without header
            df.to_csv(path, mode='a', header=False, index=False)
        else:
            raise ValueError(f"Unsupported write mode: {mode}")
        
        logger.info(f"Wrote {len(df)} rows to {path}")

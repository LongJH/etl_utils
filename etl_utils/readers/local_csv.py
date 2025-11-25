"""
Local CSV Reader - Read CSV files from local filesystem.
"""

from pathlib import Path
import pandas as pd
from typing import Any, Dict
from .base import BaseReader
try:
    from etl_utils.logger import setup_logger
except ImportError:
    from logger import setup_logger

logger = setup_logger("etl_utils.readers.local_csv")


class LocalCSVReader(BaseReader):
    """
    Reader for local CSV files using Pandas.
    
    Supports standard pandas.read_csv parameters via 'params' in config.
    """
    
    TYPE = "local-csv"
    
    def read(self, config: Dict[str, Any]) -> pd.DataFrame:
        """
        Read local CSV file.
        
        Args:
            config: Configuration dict with:
                - path: File path
                - params: (Optional) Additional pandas read_csv parameters
                
        Returns:
            DataFrame
        """
        path = config['path']
        
        # Check file existence
        if not Path(path).exists():
            raise FileNotFoundError(f"Input file not found: {path}")
        
        logger.info(f"Reading CSV from: {path}")
        
        # Support optional CSV parameters
        csv_params = config.get('params', {})
        df = pd.read_csv(path, **csv_params)
        
        logger.info(f"Loaded {len(df)} rows, {len(df.columns)} columns")
        return df

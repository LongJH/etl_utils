"""
IO Handler - Unified interface for reading and writing data.

This module serves as a factory interface to the readers and writers packages.
"""

from typing import Any, Dict
import pandas as pd
from etl_utils.readers import get_reader
from etl_utils.writers import get_writer
from etl_utils.logger import setup_logger

logger = setup_logger("etl_utils.io")


class IOHandler:
    """
    Factory class for reading and writing data in different formats.
    
    This class delegates to the appropriate reader/writer based on config type.
    
    To add a new IO type:
    1. Create a new reader file: etl_utils/readers/my_type.py
    2. Inherit from BaseReader and set TYPE = "my-type"
    3. Implement the read() method
    4. Register in etl_utils/readers/__init__.py
    
    Example of adding HDFS CSV support:
    
    # etl_utils/readers/hdfs_csv.py
    from etl_utils.readers.base import BaseReader
    
    class HDFSCSVReader(BaseReader):
        TYPE = "hdfs-csv"
        
        def read(self, config):
            # Your HDFS reading logic
            return df
    
    # Then register in etl_utils/readers/__init__.py:
    from etl_utils.readers.hdfs_csv import HDFSCSVReader
    register_reader(HDFSCSVReader)
    """
    
    @staticmethod
    def read(config: Dict[str, Any]) -> pd.DataFrame:
        """
        Read data based on configuration.
        
        Args:
            config: Input configuration dict with 'type' and other params
            
        Returns:
            DataFrame containing the data
            
        Raises:
            ValueError: If type is not supported
        """
        io_type = config.get('type')
        
        if not io_type:
            raise ValueError("Config must specify 'type'")
        
        # Get appropriate reader and delegate
        reader = get_reader(io_type)
        return reader.read(config)
    
    @staticmethod
    def write(df: pd.DataFrame, config: Dict[str, Any]):
        """
        Write DataFrame based on configuration.
        
        Args:
            df: DataFrame to write
            config: Output configuration dict with 'type' and other params
            
        Raises:
            ValueError: If type is not supported
        """
        io_type = config.get('type')
        
        if not io_type:
            raise ValueError("Config must specify 'type'")
        
        # Get appropriate writer and delegate
        writer = get_writer(io_type)
        writer.write(df, config)

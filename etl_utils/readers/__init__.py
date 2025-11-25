"""
Readers package - Auto-discovery and registration of all readers.
"""

from .base import BaseReader
from .local_csv import LocalCSVReader
from .local_parquet import LocalParquetReader
from .hdfs_csv import HDFSCSVReader
from .hdfs_parquet import HDFSParquetReader
from .spark_hive import SparkHiveReader

# Registry of all available readers
_READER_REGISTRY = {}


def register_reader(reader_class):
    """
    Register a reader class.
    
    Args:
        reader_class: Reader class to register
    """
    if reader_class.TYPE is None:
        raise ValueError(f"Reader {reader_class.__name__} must define TYPE")
    
    _READER_REGISTRY[reader_class.TYPE] = reader_class


def get_reader(reader_type: str) -> BaseReader:
    """
    Get reader instance by type.
    
    Args:
        reader_type: Type string (e.g., 'local-csv')
        
    Returns:
        Reader instance
        
    Raises:
        ValueError: If reader type not found
    """
    if reader_type not in _READER_REGISTRY:
        raise ValueError(
            f"Unknown reader type: {reader_type}. "
            f"Available types: {list(_READER_REGISTRY.keys())}"
        )
    
    reader_class = _READER_REGISTRY[reader_type]
    return reader_class()


# Auto-register all built-in readers
register_reader(LocalCSVReader)
register_reader(LocalParquetReader)
register_reader(HDFSCSVReader)
register_reader(HDFSParquetReader)
register_reader(SparkHiveReader)


__all__ = ['BaseReader', 'get_reader', 'register_reader']

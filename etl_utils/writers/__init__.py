"""
Writers package - Auto-discovery and registration of all writers.
"""

from .base import BaseWriter
from .local_csv import LocalCSVWriter
from .local_parquet import LocalParquetWriter
from .hdfs_csv import HDFSCSVWriter
from .hdfs_parquet import HDFSParquetWriter
from .spark_hive import SparkHiveWriter

# Registry of all available writers
_WRITER_REGISTRY = {}


def register_writer(writer_class):
    """
    Register a writer class.
    
    Args:
        writer_class: Writer class to register
    """
    if writer_class.TYPE is None:
        raise ValueError(f"Writer {writer_class.__name__} must define TYPE")
    
    _WRITER_REGISTRY[writer_class.TYPE] = writer_class


def get_writer(writer_type: str) -> BaseWriter:
    """
    Get writer instance by type.
    
    Args:
        writer_type: Type string (e.g., 'local-csv')
        
    Returns:
        Writer instance
        
    Raises:
        ValueError: If writer type not found
    """
    if writer_type not in _WRITER_REGISTRY:
        raise ValueError(
            f"Unknown writer type: {writer_type}. "
            f"Available types: {list(_WRITER_REGISTRY.keys())}"
        )
    
    writer_class = _WRITER_REGISTRY[writer_type]
    return writer_class()


# Auto-register all built-in writers
register_writer(LocalCSVWriter)
register_writer(LocalParquetWriter)
register_writer(HDFSCSVWriter)
register_writer(HDFSParquetWriter)
register_writer(SparkHiveWriter)


__all__ = ['BaseWriter', 'get_writer', 'register_writer']

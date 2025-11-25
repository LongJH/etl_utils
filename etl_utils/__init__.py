"""
ETL Utils - A lightweight configuration-driven ETL framework.

This package provides core utilities for building flexible ETL pipelines
that can run with Pandas (local) or Spark (distributed).
"""

__version__ = "0.1.0"

from etl_utils.context import Context
from etl_utils.core import ETLStep
from etl_utils.process import ETLProcess

__all__ = ["Context", "ETLStep", "ETLProcess"]

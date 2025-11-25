"""
Base Writer - Abstract base class for all data writers.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict
import pandas as pd


class BaseWriter(ABC):
    """
    Abstract base class for all data writers.
    
    Subclasses should:
    1. Define a TYPE class variable (e.g., 'local-csv')
    2. Implement the write() method
    """
    
    TYPE: str = None  # Must be overridden by subclass
    
    @abstractmethod
    def write(self, df: pd.DataFrame, config: Dict[str, Any]):
        """
        Write DataFrame to destination.
        
        Args:
            df: DataFrame to write
            config: Writer configuration dict
        """
        pass

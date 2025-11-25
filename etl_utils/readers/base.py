"""
Base Reader - Abstract base class for all data readers.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict
import pandas as pd


class BaseReader(ABC):
    """
    Abstract base class for all data readers.
    
    Subclasses should:
    1. Define a TYPE class variable (e.g., 'local-csv')
    2. Implement the read() method
    """
    
    TYPE: str = None  # Must be overridden by subclass
    
    @abstractmethod
    def read(self, config: Dict[str, Any]) -> pd.DataFrame:
        """
        Read data from source.
        
        Args:
            config: Reader configuration dict
            
        Returns:
            DataFrame containing the data
        """
        pass

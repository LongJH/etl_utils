"""
Context module - Manages global state and data flow between ETL steps.
"""

from typing import Any, Dict, Optional
import pandas as pd
from etl_utils.logger import setup_logger

logger = setup_logger("etl_utils.context")


class Context:
    """
    Context object that holds the state of an ETL process.
    
    Responsibilities:
    - Store global variables (e.g., run_date, job_id)
    - Cache DataFrames in memory for efficient step chaining
    - Provide variable substitution for configuration paths
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the Context.
        
        Args:
            config: Full configuration dictionary from YAML
        """
        self.config = config or {}
        
        # Global variables from config.global
        self.vars: Dict[str, Any] = self.config.get('global', {})
        
        # In-memory DataFrame cache: {dataset_alias: DataFrame}
        self._data_cache: Dict[str, pd.DataFrame] = {}
        
        # Spark session (lazy loaded if needed)
        self._spark = None
        
        logger.info(f"Context initialized with variables: {list(self.vars.keys())}")
    
    def get_variable(self, key: str, default: Any = None) -> Any:
        """
        Get a global variable value.
        
        Args:
            key: Variable name
            default: Default value if key not found
            
        Returns:
            Variable value
        """
        return self.vars.get(key, default)
    
    def set_variable(self, key: str, value: Any):
        """
        Set a global variable.
        
        Args:
            key: Variable name
            value: Variable value
        """
        self.vars[key] = value
        logger.debug(f"Set variable: {key} = {value}")
    
    def get_data(self, alias: str) -> Optional[pd.DataFrame]:
        """
        Retrieve DataFrame from memory cache.
        
        Args:
            alias: Dataset alias name
            
        Returns:
            DataFrame if exists, None otherwise
        """
        df = self._data_cache.get(alias)
        if df is not None:
            logger.info(f"Retrieved dataset '{alias}' from memory ({len(df)} rows)")
        return df
    
    def set_data(self, alias: str, df: pd.DataFrame):
        """
        Store DataFrame in memory cache.
        
        Args:
            alias: Dataset alias name
            df: DataFrame to cache
        """
        self._data_cache[alias] = df
        logger.info(f"Cached dataset '{alias}' in memory ({len(df)} rows)")
    
    def substitute_vars(self, template: str) -> str:
        """
        Replace {variable} placeholders in a string with actual values.
        
        Args:
            template: String with {var} placeholders
            
        Returns:
            String with variables substituted
            
        Example:
            >>> ctx = Context({'global': {'run_date': '2023-10-27'}})
            >>> ctx.substitute_vars("{run_date}/data.csv")
            '2023-10-27/data.csv'
        """
        result = template
        for key, value in self.vars.items():
            result = result.replace(f"{{{key}}}", str(value))
        return result
    
    @property
    def spark(self):
        """
        Get or create Spark session (lazy loading).
        Only initialized when first accessed.
        """
        if self._spark is None:
            try:
                from pyspark.sql import SparkSession
                self._spark = SparkSession.builder.getOrCreate()
                logger.info("Spark session initialized")
            except ImportError:
                logger.warning("PySpark not available. Spark operations will fail.")
        return self._spark

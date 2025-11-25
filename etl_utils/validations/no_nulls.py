"""
No Nulls Validator - Check that specified columns have no null values.
"""

import pandas as pd
from typing import Any, Dict
from .base import BaseValidator, ValidationError


class NoNullsValidator(BaseValidator):
    """
    Validator to check that specified columns have no null values.
    
    Rule format:
    {
        'type': 'no_nulls',
        'columns': ['col1', 'col2'],
        'level': 'error'
    }
    """
    
    TYPE = "no_nulls"
    
    def validate(self, df: pd.DataFrame, rule: Dict[str, Any]):
        """
        Check that specified columns have no null values.
        
        Args:
            df: DataFrame to validate
            rule: Validation rule with 'columns' list
            
        Raises:
            ValidationError: If any specified column has null values
        """
        columns = rule.get('columns', [])
        
        for col in columns:
            if col not in df.columns:
                raise ValidationError(f"Column '{col}' not found in DataFrame")
            
            null_count = df[col].isna().sum()
            if null_count > 0:
                raise ValidationError(f"Column '{col}' has {null_count} null values")

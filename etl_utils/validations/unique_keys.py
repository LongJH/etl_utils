"""
Unique Keys Validator - Check that specified columns form a unique key.
"""

import pandas as pd
from typing import Any, Dict
from .base import BaseValidator, ValidationError


class UniqueKeysValidator(BaseValidator):
    """
    Validator to check that specified columns form a unique key (no duplicates).
    
    Rule format:
    {
        'type': 'unique_keys',
        'columns': ['id', 'date'],
        'level': 'error'
    }
    """
    
    TYPE = "unique_keys"
    
    def validate(self, df: pd.DataFrame, rule: Dict[str, Any]):
        """
        Check that specified columns form a unique key.
        
        Args:
            df: DataFrame to validate
            rule: Validation rule with 'columns' list
            
        Raises:
            ValidationError: If duplicates are found
        """
        columns = rule.get('columns', [])
        
        if not columns:
            raise ValidationError("No columns specified for unique_keys validation")
        
        for col in columns:
            if col not in df.columns:
                raise ValidationError(f"Column '{col}' not found in DataFrame")
        
        # Check for duplicates
        duplicates = df.duplicated(subset=columns, keep=False)
        dup_count = duplicates.sum()
        
        if dup_count > 0:
            raise ValidationError(
                f"Found {dup_count} duplicate rows based on columns {columns}"
            )

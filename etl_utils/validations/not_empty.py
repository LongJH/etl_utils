"""
Not Empty Validator - Check that DataFrame has at least one row.
"""

import pandas as pd
from typing import Any, Dict
from .base import BaseValidator, ValidationError


class NotEmptyValidator(BaseValidator):
    """
    Validator to check that DataFrame is not empty.
    
    Rule format:
    {
        'type': 'not_empty',
        'level': 'error'
    }
    """
    
    TYPE = "not_empty"
    
    def validate(self, df: pd.DataFrame, rule: Dict[str, Any]):
        """
        Check that DataFrame has at least one row.
        
        Args:
            df: DataFrame to validate
            rule: Validation rule (not used for this validator)
            
        Raises:
            ValidationError: If DataFrame is empty
        """
        if len(df) == 0:
            raise ValidationError("DataFrame is empty (0 rows)")

"""
Duplicate Values Validator - Check for duplicate values in specific field(s).
"""

import pandas as pd
from typing import Any, Dict
from .base import BaseValidator, ValidationError


class DuplicateValuesValidator(BaseValidator):
    """
    Validator to check for duplicate values in a specific field or combination of fields.
    
    Rule format (single field):
    {
        'type': 'duplicate_values',
        'field': 'order_id',
        'level': 'error'
    }
    
    Rule format (multiple fields):
    {
        'type': 'duplicate_values',
        'fields': ['user_id', 'date'],
        'level': 'warning'
    }
    """
    
    TYPE = "duplicate_values"
    
    def validate(self, df: pd.DataFrame, rule: Dict[str, Any]):
        """
        Check for duplicate values in specified field(s).
        
        Args:
            df: DataFrame to validate
            rule: Validation rule with 'field' (str) or 'fields' (list)
            
        Raises:
            ValidationError: If duplicates are found
        """
        # Get field(s) to check
        field = rule.get('field')
        fields = rule.get('fields', [])
        
        # Determine which fields to check
        if field:
            check_columns = [field]
        elif fields:
            check_columns = fields
        else:
            raise ValueError("Either 'field' or 'fields' must be specified for duplicate_values validation")
        
        # Validate columns exist
        for col in check_columns:
            if col not in df.columns:
                raise ValidationError(f"Column '{col}' not found in DataFrame")
        
        # Check for duplicates
        duplicates = df.duplicated(subset=check_columns, keep=False)
        dup_count = duplicates.sum()
        
        if dup_count > 0:
            # Get sample of duplicate values for error message
            dup_values = df[duplicates][check_columns].drop_duplicates().head(5)
            
            error_msg = f"Found {dup_count} duplicate rows based on field(s) {check_columns}. "
            error_msg += f"Sample duplicates:\n{dup_values.to_string()}"
            
            raise ValidationError(error_msg)

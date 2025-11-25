"""
Freshness Validator - Check that date column contains values >= threshold.
"""

import pandas as pd
from typing import Any, Dict
from .base import BaseValidator, ValidationError


class FreshnessValidator(BaseValidator):
    """
    Validator to check data freshness based on a date column.
    
    Rule format:
    {
        'type': 'freshness',
        'field': 'transaction_date',
        'threshold': '2023-10-27',
        'level': 'warning'
    }
    """
    
    TYPE = "freshness"
    
    def validate(self, df: pd.DataFrame, rule: Dict[str, Any]):
        """
        Check that a date column contains values >= threshold date.
        
        Args:
            df: DataFrame to validate
            rule: Validation rule with 'field' and 'threshold'
            
        Raises:
            ValidationError: If max date is less than threshold
        """
        field = rule.get('field')
        threshold = rule.get('threshold')
        
        if field not in df.columns:
            raise ValidationError(f"Date field '{field}' not found in DataFrame")
        
        # Convert threshold to datetime
        try:
            threshold_date = pd.to_datetime(threshold)
        except Exception as e:
            raise ValidationError(f"Invalid threshold date format: {threshold}")
        
        # Convert column to datetime if needed
        date_col = pd.to_datetime(df[field])
        
        # Check if any dates are older than threshold
        max_date = date_col.max()
        if pd.isna(max_date) or max_date < threshold_date:
            raise ValidationError(
                f"Data freshness check failed: max date {max_date} < threshold {threshold_date}"
            )

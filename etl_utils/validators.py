"""
Validators - Data quality validation framework.

This module serves as a factory interface to the validations package.
"""

from typing import Any, Dict, List
import pandas as pd
from etl_utils.validations import get_validator, ValidationError
from etl_utils.logger import setup_logger

logger = setup_logger("etl_utils.validators")


class Validator:
    """
    Centralized validation logic for data quality checks.
    
    This class delegates to specific validator implementations based on rule type.
    
    To add a new validation type:
    1. Create a new validator file: etl_utils/validations/my_check.py
    2. Inherit from BaseValidator and set TYPE = "my_check"
    3. Implement the validate() method
    4. Register in etl_utils/validations/__init__.py
    
    Example of adding a custom validator:
    
    # etl_utils/validations/row_count.py
    from etl_utils.validations.base import BaseValidator, ValidationError
    
    class RowCountValidator(BaseValidator):
        TYPE = "row_count"
        
        def validate(self, df, rule):
            min_rows = rule.get('min_rows', 0)
            if len(df) < min_rows:
                raise ValidationError(f"Expected >= {min_rows} rows, got {len(df)}")
    
    # Then register in etl_utils/validations/__init__.py:
    from etl_utils.validations.row_count import RowCountValidator
    register_validator(RowCountValidator)
    """
    
    @staticmethod
    def validate(df: pd.DataFrame, rules: List[Dict[str, Any]], dataset_name: str = "dataset"):
        """
        Run a list of validation rules on a DataFrame.
        
        Args:
            df: DataFrame to validate
            rules: List of validation rule dictionaries
            dataset_name: Name of dataset for logging
            
        Raises:
            ValidationError: If any error-level validation fails
        """
        if not rules:
            return
        
        logger.info(f"Running {len(rules)} validation(s) on '{dataset_name}'")
        
        for rule in rules:
            validation_type = rule.get('type')
            level = rule.get('level', 'error')  # Default to error
            
            if not validation_type:
                logger.warning("Validation rule missing 'type' field, skipping")
                continue
            
            try:
                # Get validator and execute
                validator = get_validator(validation_type)
                validator.validate(df, rule)
                
                logger.info(f"[PASS] Validation passed: {validation_type}")
                
            except ValueError as e:
                # Validator type not found
                logger.warning(f"Unknown validation type '{validation_type}': {e}")
                
            except ValidationError as e:
                # Handle based on severity level
                if level == 'error':
                    logger.error(f"[FAIL] Validation FAILED (error): {e}")
                    raise  # Re-raise to stop execution
                elif level == 'warning':
                    logger.warning(f"[WARN] Validation FAILED (warning): {e}")
                    # Continue execution

"""
Validations package - Auto-discovery and registration of all validators.
"""

from .base import BaseValidator, ValidationError
from .not_empty import NotEmptyValidator
from .no_nulls import NoNullsValidator
from .freshness import FreshnessValidator
from .unique_keys import UniqueKeysValidator
from .duplicate_values import DuplicateValuesValidator

# Registry of all available validators
_VALIDATOR_REGISTRY = {}


def register_validator(validator_class):
    """
    Register a validator class.
    
    Args:
        validator_class: Validator class to register
    """
    if validator_class.TYPE is None:
        raise ValueError(f"Validator {validator_class.__name__} must define TYPE")
    
    _VALIDATOR_REGISTRY[validator_class.TYPE] = validator_class


def get_validator(validator_type: str) -> BaseValidator:
    """
    Get validator instance by type.
    
    Args:
        validator_type: Type string (e.g., 'not_empty')
        
    Returns:
        Validator instance
        
    Raises:
        ValueError: If validator type not found
    """
    if validator_type not in _VALIDATOR_REGISTRY:
        raise ValueError(
            f"Unknown validator type: {validator_type}. "
            f"Available types: {list(_VALIDATOR_REGISTRY.keys())}"
        )
    
    validator_class = _VALIDATOR_REGISTRY[validator_type]
    return validator_class()


# Auto-register all built-in validators
register_validator(NotEmptyValidator)
register_validator(NoNullsValidator)
register_validator(FreshnessValidator)
register_validator(UniqueKeysValidator)
register_validator(DuplicateValuesValidator)


__all__ = ['BaseValidator', 'ValidationError', 'get_validator', 'register_validator']

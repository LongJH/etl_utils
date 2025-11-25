"""
Core ETL Step - Abstract base class for all ETL transformations.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict
import pandas as pd
from etl_utils.context import Context
from etl_utils.io import IOHandler
from etl_utils.validators import Validator
from etl_utils.logger import setup_logger

logger = setup_logger("etl_utils.core")


class ETLStep(ABC):
    """
    Abstract base class for all ETL steps.
    
    Lifecycle:
    1. Load inputs (from memory or file)
    2. Validate inputs
    3. Execute transform (user-defined logic)
    4. Validate outputs
    5. Write outputs (to memory and/or file)
    
    Users should:
    - Inherit from this class
    - Implement the `transform()` method with their business logic
    """
    
    def __init__(self, name: str, config: Dict[str, Any]):
        """
        Initialize an ETL step.
        
        Args:
            name: Unique name of this step
            config: Step configuration (from YAML)
        """
        self.name = name
        self.config = config
        
        # Extract sub-configs
        self.inputs_config = config.get('inputs', {})
        self.outputs_config = config.get('outputs', {})
        
        logger.info(f"Initialized step '{name}'")
    
    def run(self, context: Context) -> Dict[str, pd.DataFrame]:
        """
        Execute the full ETL step lifecycle.
        
        Args:
            context: Shared context object
            
        Returns:
            Dictionary of output DataFrames
        """
        logger.info(f"{'='*60}")
        logger.info(f"Running step: {self.name}")
        logger.info(f"{'='*60}")
        
        # Store context for use in validation
        self.context = context
        
        # Step 1: Load inputs
        inputs = self._load_inputs(context)
        
        # Step 2: Validate inputs
        self._validate_inputs(inputs)
        
        # Step 3: Execute user-defined transformation
        logger.info(f"Executing transform logic...")
        outputs = self.transform(inputs, context)
        
        # Step 4: Validate outputs
        self._validate_outputs(outputs)
        
        # Step 5: Write outputs
        self._write_outputs(outputs, context)
        
        logger.info(f"Step '{self.name}' completed successfully")
        return outputs
    
    def _load_inputs(self, context: Context) -> Dict[str, pd.DataFrame]:
        """
        Load all input datasets.
        
        For each input:
        - If memory=true, try to retrieve from context cache first
        - Otherwise (or if not found), read from file/table
        
        Returns:
            Dictionary mapping input alias -> DataFrame
        """
        inputs = {}
        
        for alias, input_config in self.inputs_config.items():
            logger.info(f"Loading input: {alias}")
            
            # Substitute variables in path
            if 'path' in input_config:
                input_config['path'] = context.substitute_vars(input_config['path'])
            
            # Check memory cache first if enabled
            use_memory = input_config.get('memory', False)
            
            if use_memory:
                df = context.get_data(alias)
                if df is not None:
                    inputs[alias] = df
                    continue
                else:
                    logger.info(f"Dataset '{alias}' not found in memory, reading from source")
            
            # Read from file/table
            df = IOHandler.read(input_config)
            inputs[alias] = df
        
        return inputs
    
    def _validate_inputs(self, inputs: Dict[str, pd.DataFrame]):
        """
        Run validation rules on input datasets.
        
        Args:
            inputs: Dictionary of input DataFrames
        """
        for alias, input_config in self.inputs_config.items():
            validation_rules = input_config.get('validations', [])
            if validation_rules:
                df = inputs[alias]
                Validator.validate(df, validation_rules, dataset_name=f"input:{alias}")
    
    @abstractmethod
    def transform(
        self, 
        inputs: Dict[str, pd.DataFrame], 
        context: Context
    ) -> Dict[str, pd.DataFrame]:
        """
        User-defined transformation logic.
        
        This method MUST be implemented by subclasses.
        
        Args:
            inputs: Dictionary of input DataFrames
            context: Context object for accessing global variables
            
        Returns:
            Dictionary of output DataFrames (keys must match outputs config)
            
        Example:
            def transform(self, inputs, context):
                df = inputs['raw_data']
                # Apply transformations
                df_clean = df.dropna()
                return {'clean_data': df_clean}
        """
        pass
    
    def _validate_outputs(self, outputs: Dict[str, pd.DataFrame]):
        """
        Run validation rules on output datasets.
        
        Args:
            outputs: Dictionary of output DataFrames
        """
        for alias, output_config in self.outputs_config.items():
            validation_rules = output_config.get('validations', [])
            if validation_rules:
                if alias not in outputs:
                    raise ValueError(f"Output '{alias}' not found in transform() result")
                df = outputs[alias]
                
                # Substitute variables in validation rules
                import copy
                rules_with_vars = copy.deepcopy(validation_rules)
                for rule in rules_with_vars:
                    # Substitute variables in threshold, field values, etc.
                    for key, value in rule.items():
                        if isinstance(value, str):
                            rule[key] = self.context.substitute_vars(value) if hasattr(self, 'context') else value
                
                Validator.validate(df, rules_with_vars, dataset_name=f"output:{alias}")
    
    def _write_outputs(self, outputs: Dict[str, pd.DataFrame], context: Context):
        """
        Write all output datasets.
        
        For each output:
        - Write to file/table
        - If memory=true, also store in context cache
        
        Args:
            outputs: Dictionary of output DataFrames
            context: Context object
        """
        for alias, output_config in self.outputs_config.items():
            if alias not in outputs:
                raise ValueError(f"Output '{alias}' not found in transform() result")
            
            df = outputs[alias]
            logger.info(f"Writing output: {alias}")
            
            # Substitute variables in path/table
            if 'path' in output_config:
                output_config['path'] = context.substitute_vars(output_config['path'])
            if 'table' in output_config:
                output_config['table'] = context.substitute_vars(output_config['table'])
            
            # Write to file/table
            IOHandler.write(df, output_config)
            
            # Store in memory if enabled
            use_memory = output_config.get('memory', False)
            if use_memory:
                context.set_data(alias, df)

"""
ETL Process - Orchestrates execution of multiple ETL steps.
"""

import yaml
from typing import Any, Dict, List
from pathlib import Path
from importlib import import_module
from etl_utils.context import Context
from etl_utils.core import ETLStep
from etl_utils.logger import setup_logger

logger = setup_logger("etl_utils.process")


class ETLProcess:
    """
    ETL Process orchestrator.
    
    Responsibilities:
    - Load YAML configuration
    - Instantiate ETL steps
    - Execute steps in sequence
    - Manage error handling and logging
    """
    
    def __init__(self, config_path: str):
        """
        Initialize ETL process from YAML configuration.
        
        Args:
            config_path: Path to YAML configuration file
        """
        self.config_path = config_path
        self.config = self._load_config(config_path)
        self.name = self.config.get('name', 'unnamed_process')
        
        # Initialize context
        self.context = Context(self.config)
        
        # Initialize steps
        self.steps: List[ETLStep] = []
        self._initialize_steps()
        
        logger.info(f"ETL Process '{self.name}' initialized with {len(self.steps)} step(s)")
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """
        Load YAML configuration file.
        
        Args:
            config_path: Path to YAML file
            
        Returns:
            Configuration dictionary
        """
        path = Path(config_path)
        if not path.exists():
            raise FileNotFoundError(f"Config file not found: {config_path}")
        
        logger.info(f"Loading configuration from: {config_path}")
        
        with open(path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        
        return config
    
    def _initialize_steps(self):
        """
        Instantiate all ETL steps based on configuration.
        
        Each step config must have:
        - name: Step name
        - class: Fully qualified class name (e.g., 'steps.clean_data.CleanDataStep')
        """
        steps_config = self.config.get('steps', [])
        
        for step_config in steps_config:
            step_name = step_config.get('name')
            class_path = step_config.get('class')
            
            if not step_name or not class_path:
                raise ValueError(f"Step config must have 'name' and 'class': {step_config}")
            
            # Dynamically import the step class
            step_class = self._import_class(class_path)
            
            # Instantiate the step
            step = step_class(name=step_name, config=step_config)
            self.steps.append(step)
            
            logger.info(f"Loaded step: {step_name} ({class_path})")
    
    def _import_class(self, class_path: str):
        """
        Dynamically import a class from a module path.
        
        Args:
            class_path: Fully qualified class path (e.g., 'steps.my_step.MyStep')
            
        Returns:
            The class object
        """
        module_path, class_name = class_path.rsplit('.', 1)
        module = import_module(module_path)
        return getattr(module, class_name)
    
    def run(self):
        """
        Execute all ETL steps in sequence.
        
        Steps are executed linearly in the order defined in the configuration.
        If any step fails, the process stops immediately.
        """
        logger.info(f"\n{'#'*60}")
        logger.info(f"# Starting ETL Process: {self.name}")
        logger.info(f"{'#'*60}\n")
        
        try:
            for i, step in enumerate(self.steps, 1):
                logger.info(f"\n[{i}/{len(self.steps)}] Executing step: {step.name}")
                step.run(self.context)
            
            logger.info(f"\n{'#'*60}")
            logger.info(f"# ETL Process '{self.name}' completed successfully!")
            logger.info(f"{'#'*60}\n")
            
        except Exception as e:
            logger.error(f"\n{'#'*60}")
            logger.error(f"# ETL Process '{self.name}' FAILED")
            logger.error(f"# Error: {e}")
            logger.error(f"{'#'*60}\n")
            raise

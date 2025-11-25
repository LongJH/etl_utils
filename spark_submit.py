"""
Spark-Submit Entry Point for ETL Process

This script serves as the entry point when running ETL processes via spark-submit.
It handles Spark session initialization and ETL process execution.

Usage:
    spark-submit \\
        --master yarn \\
        --deploy-mode cluster \\
        spark_submit.py \\
        --config path/to/config.yaml

Example:
    spark-submit \\
        --master yarn \\
        --deploy-mode client \\
        --num-executors 10 \\
        --executor-memory 4G \\
        --executor-cores 2 \\
        spark_submit.py \\
        --config example/config/sales_pipeline.yaml
"""

import argparse
import sys
import logging
from pathlib import Path

# Add etl_utils to path if not installed as package
sys.path.insert(0, str(Path(__file__).parent))

from etl_utils import ETLProcess
from etl_utils.logger import setup_logger


def parse_arguments():
    """
    Parse command line arguments.
    
    Returns:
        Namespace with parsed arguments
    """
    parser = argparse.ArgumentParser(
        description='Run ETL Process via Spark-Submit',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )
    
    parser.add_argument(
        '--config',
        required=True,
        help='Path to ETL configuration YAML file'
    )
    
    parser.add_argument(
        '--log-level',
        default='INFO',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        help='Logging level (default: INFO)'
    )
    
    return parser.parse_args()


def main():
    """
    Main entry point for Spark-based ETL execution.
    """
    # Parse arguments
    args = parse_arguments()
    
    # Setup logger
    log_level = getattr(logging, args.log_level)
    logger = setup_logger(level=log_level)
    
    logger.info("="*70)
    logger.info("ETL Process - Spark-Submit Mode")
    logger.info("="*70)
    logger.info(f"Config file: {args.config}")
    logger.info(f"Log level: {args.log_level}")
    
    try:
        # Verify config file exists
        config_path = Path(args.config)
        if not config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {args.config}")
        
        # Initialize Spark Context (will be picked up by ETL process)
        try:
            from pyspark import SparkContext, SparkConf
            from pyspark.sql import SparkSession
            
            # Check if Spark is already initialized
            try:
                sc = SparkContext.getOrCreate()
                logger.info(f"Spark Context initialized: {sc.appName}")
                logger.info(f"Master: {sc.master}")
                logger.info(f"Spark Version: {sc.version}")
            except Exception as e:
                logger.warning(f"SparkContext initialization issue: {e}")
            
            # Ensure SparkSession exists
            spark = SparkSession.builder.getOrCreate()
            logger.info(f"Spark Session active: {spark.sparkContext.appName}")
            
        except ImportError:
            logger.warning("PySpark not available - will run in local Pandas mode")
        
        # Create and run ETL process
        logger.info("\nInitializing ETL Process...")
        process = ETLProcess(str(config_path))
        
        logger.info(f"Process: {process.name}")
        logger.info(f"Steps: {len(process.steps)}")
        
        # Execute
        process.run()
        
        logger.info("\n" + "="*70)
        logger.info("ETL Process completed successfully!")
        logger.info("="*70)
        
        return 0
        
    except Exception as e:
        logger.error("\n" + "="*70)
        logger.error("ETL Process FAILED!")
        logger.error(f"Error: {e}")
        logger.error("="*70)
        
        import traceback
        logger.error("\nFull traceback:")
        logger.error(traceback.format_exc())
        
        return 1


if __name__ == "__main__":
    sys.exit(main())

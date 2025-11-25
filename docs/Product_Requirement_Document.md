# Product Requirement Document (PRD) - Configurable ETL Framework

## 1. Introduction
This document outlines the requirements for a lightweight, configuration-driven ETL (Extract, Transform, Load) framework. The framework is designed to standardize data processing workflows while maintaining high flexibility for data analysts. It supports both local Python development (Jupyter) and distributed Spark execution.

## 2. Objectives
*   **Standardization**: Define ETL processes as a sequence of configurable steps.
*   **Flexibility**: Support various data sources (CSV, Parquet, Hive) and execution engines (Pandas, Spark).
*   **Quality Assurance**: Integrated data validation with configurable severity levels.
*   **Developer Experience**: Seamless integration with Jupyter Notebooks for interactive development and debugging.

## 3. Functional Requirements

### 3.1 ETL Process Structure
*   **REQ-01**: An ETL Process consists of one or more ordered ETL Steps.
*   **REQ-02**: The framework must support linear execution of steps.
*   **REQ-03**: The entire process must be driven by a configuration file (YAML) and an entry point script.

### 3.2 ETL Step Configuration
*   **REQ-04**: Each step must support **multiple inputs** and **multiple outputs**.
*   **REQ-05**: Input/Output locations must be configurable (e.g., file paths, table names).
*   **REQ-06**: Input/Output types must be configurable (e.g., `local-csv`, `hdfs-parquet`, `spark-hive`).
*   **REQ-07**: The framework must allow easy extension of supported IO types.
*   **REQ-08**: Steps must support a "Memory Fallback" mechanism for inputs:
    *   If configured, the step attempts to retrieve data from the process memory (Context).
    *   If not found in memory, it falls back to reading from the configured physical path.
*   **REQ-09**: Output configuration must support write modes (e.g., `overwrite`, `append`, `ignore`, `error`).

### 3.3 Data Validation
*   **REQ-10**: Validation rules can be attached to any specific input or output dataset.
*   **REQ-11**: Common validation types must be supported (e.g., file existence, non-empty check, freshness check, unique key check).
*   **REQ-12**: Validation failures must support different severity levels:
    *   **Error**: Aborts the ETL process immediately.
    *   **Warning**: Logs a warning but continues execution.

### 3.4 Execution & Context
*   **REQ-13**: A `Context` object must exist to manage the lifecycle of the process.
    *   Stores global variables (e.g., `run_date`, `job_id`).
    *   Acts as a data store for passing DataFrames between steps in memory.
*   **REQ-14**: Support for **Local Execution** using Python/Pandas.
*   **REQ-15**: Support for **Spark Execution** (Local or Cluster).
    *   Spark Session management should be handled by the framework (or `etl_utils`).

### 3.5 Logging & Monitoring
*   **REQ-16**: The system must provide a unified logger.
*   **REQ-17**: Logs should capture step start/end, validation results, and errors.

### 3.6 Jupyter Compatibility
*   **REQ-18**: Analysts must be able to import individual ETL Steps in a Jupyter Notebook.
*   **REQ-19**: Steps must be instantiable and runnable (e.g., `step.run()`) independently of the full pipeline for debugging.

## 4. Non-Functional Requirements
*   **Simplicity**: The codebase should be concise and easy for non-engineers to understand.
*   **Extensibility**: Adding new Step logic or IO handlers should not require modifying core framework code.
*   **Environment**: Dependencies should be manageable via standard tools (poetry/uv).

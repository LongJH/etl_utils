# Functional Design Document (FDD) - ETL Framework

## 1. Architecture Overview

The framework operates on a **Pipeline** pattern. A `Process` orchestrates a sequence of `Steps`. Data flows between steps via a `Context` object (in-memory) or physical storage (files/tables).

```mermaid
classDiagram
    class ETLProcess {
        +run()
    }
    class ETLStep {
        +run(context)
        +transform(inputs, context)
    }
    class Context {
        +variables: dict
        +data_frames: dict
        +get_data(name)
        +set_data(name, df)
    }
    class IOHandler {
        +read(config)
        +write(df, config)
    }
    class Validator {
        +validate(df, rules)
    }

    ETLProcess *-- ETLStep
    ETLStep ..> Context
    ETLStep ..> IOHandler
    ETLStep ..> Validator
```

## 2. Configuration Design (YAML)

The configuration file is the control center. It defines global settings and the specific behavior of each step.

### 2.1 Schema Structure
```yaml
name: "process_name"
global:
  run_date: "2023-10-27"
  base_path: "/data/warehouse"
  spark_config: ...

steps:
  - name: "step_unique_name"
    class: "module.path.ClassName"
    
    # Dictionary of Inputs
    inputs:
      dataset_alias_1:
        type: "local-csv" # or spark-hive, etc.
        path: "{base_path}/input.csv"
        memory: true      # Optional: Check Context for 'dataset_alias_1' first
        validations:      # List of checks
          - type: "not_empty"
            level: "error"
            
    # Dictionary of Outputs
    outputs:
      dataset_alias_2:
        type: "spark-hive"
        table: "db.table_name"
        mode: "overwrite" # append, overwrite, ignore, error
        memory: true      # Optional: Save to Context as 'dataset_alias_2'
        validations:
          - type: "freshness"
            field: "dt"
            threshold: "{run_date}"
            level: "warning"
```

## 3. Core Components Design

### 3.1 `etl_utils.core.Context`
*   **Purpose**: Holds state and data.
*   **Attributes**:
    *   `conf`: The full configuration dictionary.
    *   `vars`: Global variables (e.g., `run_date`).
    *   `_data_cache`: Dictionary mapping `dataset_alias` -> `DataFrame`.
    *   `spark`: SparkSession instance (lazy loaded).
*   **Methods**:
    *   `get_input(alias, input_config)`: 
        1. Checks `_data_cache` if `input_config['memory']` is True.
        2. If miss, calls `IOHandler.read(input_config)`.
    *   `set_output(alias, df, output_config)`:
        1. Calls `IOHandler.write(df, output_config)`.
        2. If `output_config['memory']` is True, stores `df` in `_data_cache`.

### 3.2 `etl_utils.core.ETLStep` (Abstract Base Class)
*   **Purpose**: Template for all user logic.
*   **Lifecycle (`run` method)**:
    1.  **Resolve Inputs**: Iterate through `config['inputs']`. Call `context.get_input()`.
    2.  **Validate Inputs**: Run configured validations on input DataFrames.
    3.  **Transform**: Call abstract `transform(inputs, context)`. User implements this.
    4.  **Validate Outputs**: Run configured validations on result DataFrames.
    5.  **Write Outputs**: Iterate through `config['outputs']`. Call `context.set_output()`.

### 3.3 `etl_utils.io.IOHandler`
*   **Purpose**: Abstract IO details.
*   **Design**: Factory pattern or simple dispatch based on `type` string.
*   **Supported Types**:
    *   `local-csv`, `local-parquet` (Pandas)
    *   `spark-csv`, `spark-parquet`, `spark-hive` (Spark)
*   **Write Modes**:
    *   Pandas: `mode='w'` (overwrite), `mode='a'` (append).
    *   Spark: `.mode("overwrite")`, `.mode("append")`.

### 3.4 `etl_utils.validators.Validator`
*   **Purpose**: Data quality checks.
*   **Logic**:
    *   Receives `DataFrame`, `rules` list, and `level`.
    *   Executes check.
    *   If fail:
        *   `level: error` -> Raise Exception.
        *   `level: warning` -> Log Warning.

## 4. Jupyter & Development Workflow
*   **Isolation**: Since `ETLStep` takes `inputs` (dict of DFs) and `context` as arguments, a user can manually create dummy DataFrames and a mock Context to test `transform` logic without reading actual files.
*   **Interactive Run**:
    ```python
    step = MyStep(config=...)
    # Manually trigger read
    inputs = step.load_inputs(ctx) 
    # Run logic
    out = step.transform(inputs, ctx)
    ```

## 5. Implementation Roadmap
1.  **Scaffold**: Project structure.
2.  **Utils**: `Context`, `IOHandler`, `Validator`.
3.  **Base**: `ETLStep`.
4.  **Runner**: `ETLProcess` (loads YAML, instantiates steps).

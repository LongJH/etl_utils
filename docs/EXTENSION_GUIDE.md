# 扩展指南 - 如何添加新的 IO 类型和校验器

本文档说明如何扩展 ETL 框架，添加自定义的 Reader、Writer 和 Validator。

## 目录结构

```
etl_utils/
├── readers/           # 所有 Reader 实现
│   ├── base.py       # BaseReader 基类
│   ├── local_csv.py  # 本地 CSV Reader
│   └── __init__.py   # 注册器
├── writers/           # 所有 Writer 实现
│   ├── base.py       # BaseWriter 基类
│   ├── local_csv.py  # 本地 CSV Writer
│   └── __init__.py   # 注册器
└── validations/       # 所有 Validator 实现
    ├── base.py       # BaseValidator 基类
    ├── not_empty.py  # 非空校验
    └── __init__.py   # 注册器
```

---

## 1. 添加新的 Reader

### 步骤 1: 创建 Reader 文件

在 `etl_utils/readers/` 目录创建新文件，例如 `hdfs_csv.py`：

```python
"""
HDFS CSV Reader - Read CSV files from HDFS.
"""

import pandas as pd
from typing import Any, Dict
from etl_utils.readers.base import BaseReader
from etl_utils.logger import setup_logger

logger = setup_logger("etl_utils.readers.hdfs_csv")


class HDFSCSVReader(BaseReader):
    """
    Reader for CSV files stored in HDFS.
    """
    
    # 定义类型标识（必须）
    TYPE = "hdfs-csv"
    
    def read(self, config: Dict[str, Any]) -> pd.DataFrame:
        """
        读取 HDFS CSV 文件
        
        Args:
            config: 配置字典，包含:
                - path: HDFS 路径
                - hdfs_host: HDFS 主机地址
                - hdfs_port: HDFS 端口
                
        Returns:
            DataFrame
        """
        path = config['path']
        hdfs_host = config.get('hdfs_host', 'localhost')
        hdfs_port = config.get('hdfs_port', 9000)
        
        logger.info(f"Reading CSV from HDFS: {path}")
        
        # 你的 HDFS 读取逻辑
        # 示例 (需要安装 hdfs3 或类似库):
        # from hdfs3 import HDFileSystem
        # hdfs = HDFileSystem(host=hdfs_host, port=hdfs_port)
        # with hdfs.open(path, 'rb') as f:
        #     df = pd.read_csv(f)
        
        # 简化示例：直接读取本地文件
        df = pd.read_csv(path)
        
        logger.info(f"Loaded {len(df)} rows from HDFS")
        return df
```

### 步骤 2: 注册 Reader

在 `etl_utils/readers/__init__.py` 中导入并注册：

```python
from etl_utils.readers.hdfs_csv import HDFSCSVReader

# 添加到自动注册列表
register_reader(HDFSCSVReader)
```

### 步骤 3: 在配置中使用

现在可以在 YAML 配置中使用新的 Reader：

```yaml
inputs:
  sales_data:
    type: "hdfs-csv"
    path: "/data/sales/2023/sales.csv"
    hdfs_host: "namenode.example.com"
    hdfs_port: 9000
```

---

## 2. 添加新的 Writer

### 步骤 1: 创建 Writer 文件

在 `etl_utils/writers/` 目录创建新文件，例如 `mysql.py`：

```python
"""
MySQL Writer - Write data to MySQL table.
"""

import pandas as pd
from typing import Any, Dict
from etl_utils.writers.base import BaseWriter
from etl_utils.logger import setup_logger

logger = setup_logger("etl_utils.writers.mysql")


class MySQLWriter(BaseWriter):
    """
    Writer for MySQL database tables.
    """
    
    TYPE = "mysql"
    
    def write(self, df: pd.DataFrame, config: Dict[str, Any]):
        """
        写入 MySQL 表
        
        Args:
            df: 要写入的 DataFrame
            config: 配置字典，包含:
                - host: MySQL 主机
                - database: 数据库名
                - table: 表名
                - user: 用户名
                - password: 密码
                - mode: 'replace' 或 'append'
        """
        host = config['host']
        database = config['database']
        table = config['table']
        user = config.get('user', 'root')
        password = config.get('password', '')
        mode = config.get('mode', 'replace')
        
        logger.info(f"Writing to MySQL: {database}.{table}")
        
        # 使用 SQLAlchemy 连接
        from sqlalchemy import create_engine
        
        connection_string = f"mysql+pymysql://{user}:{password}@{host}/{database}"
        engine = create_engine(connection_string)
        
        # 写入数据
        if_exists = 'replace' if mode == 'overwrite' else 'append'
        df.to_sql(table, engine, if_exists=if_exists, index=False)
        
        logger.info(f"Wrote {len(df)} rows to {database}.{table}")
```

### 步骤 2: 注册 Writer

在 `etl_utils/writers/__init__.py` 中注册：

```python
from etl_utils.writers.mysql import MySQLWriter

register_writer(MySQLWriter)
```

### 步骤 3: 在配置中使用

```yaml
outputs:
  sales_report:
    type: "mysql"
    host: "mysql.example.com"
    database: "analytics"
    table: "sales_summary"
    user: "etl_user"
    password: "secure_password"
    mode: "overwrite"
```

---

## 3. 添加新的 Validator

### 步骤 1: 创建 Validator 文件

在 `etl_utils/validations/` 目录创建新文件，例如 `row_count.py`：

```python
"""
Row Count Validator - Check minimum/maximum row count.
"""

import pandas as pd
from typing import Any, Dict
from etl_utils.validations.base import BaseValidator, ValidationError


class RowCountValidator(BaseValidator):
    """
    Validator to check row count constraints.
    
    Rule format:
    {
        'type': 'row_count',
        'min_rows': 100,
        'max_rows': 10000,
        'level': 'error'
    }
    """
    
    TYPE = "row_count"
    
    def validate(self, df: pd.DataFrame, rule: Dict[str, Any]):
        """
        Check row count constraints.
        
        Args:
            df: DataFrame to validate
            rule: Validation rule with 'min_rows' and/or 'max_rows'
            
        Raises:
            ValidationError: If row count is out of range
        """
        row_count = len(df)
        min_rows = rule.get('min_rows')
        max_rows = rule.get('max_rows')
        
        if min_rows is not None and row_count < min_rows:
            raise ValidationError(
                f"Row count {row_count} is less than minimum {min_rows}"
            )
        
        if max_rows is not None and row_count > max_rows:
            raise ValidationError(
                f"Row count {row_count} exceeds maximum {max_rows}"
            )
```

### 步骤 2: 注册 Validator

在 `etl_utils/validations/__init__.py` 中注册：

```python
from etl_utils.validations.row_count import RowCountValidator

register_validator(RowCountValidator)
```

### 步骤 3: 在配置中使用

```yaml
validations:
  - type: "row_count"
    min_rows: 1
    max_rows: 1000000
    level: "error"
```

---

## 4. 总结

添加新功能只需 **3 个简单步骤**：

1. **创建实现文件** - 在对应目录创建新的 `.py` 文件
2. **注册** - 在 `__init__.py` 中导入并注册
3. **使用** - 在 YAML 配置中引用

### 核心规则

- **TYPE 属性**: 每个类必须定义 `TYPE` 类变量
- **继承基类**: Reader 继承 `BaseReader`，Writer 继承 `BaseWriter`，Validator 继承 `BaseValidator`
- **实现方法**: 
  - Reader: `read(config) -> DataFrame`
  - Writer: `write(df, config)`
  - Validator: `validate(df, rule)` - 失败时抛出 `ValidationError`

这样的设计让框架具有极高的可扩展性！

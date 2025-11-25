# ETL Utils Framework

一个轻量级、配置驱动的ETL框架，支持本地Pandas和分布式Spark执行。

## ✨ 特性

- **配置驱动**: 通过YAML文件定义ETL流程
- **模块化**: ETL流程由可复用的Step组成
- **工厂模式**: 灵活扩展IO类型和校验器
- **多格式支持**: CSV, Parquet (可扩展至HDFS, Hive, MySQL等)
- **数据校验**: 内置多种校验规则，可配置错误/警告级别
- **内存优化**: 支持Step间内存数据传递
- **Jupyter友好**: 可在Notebook中单独开发和测试Step

## 🚀 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 运行示例

```bash
cd example
python main.py
```

## 🚀 执行模式

### 模式 1: 本地 Python 执行 (Pandas)

适用于开发、测试和小数据集处理：

```bash
# 直接运行 Python 脚本
cd example
python main.py
```

### 模式 2: Spark-Submit (分布式)

适用于大数据集和生产环境：

```bash
# 提交到 Spark 集群
spark-submit \
  --master yarn \
  --deploy-mode cluster \
  --num-executors 10 \
  --executor-memory 4G \
  --executor-cores 2 \
  spark_submit.py \
  --config example/config/sales_pipeline.yaml

# 或本地 Spark 模式
spark-submit \
  --master local[*] \
  spark_submit.py \
  --config example/config/sales_pipeline.yaml
```

**Spark-Submit 参数:**
- `--master`: Spark master URL (yarn, local[*], spark://...)
- `--deploy-mode`: client 或 cluster
- `--config`: ETL 配置文件路径

### 项目结构

```
etl_utils/                 # 核心框架包
├── readers/              # Reader工厂 (可扩展)
│   ├── local_csv.py
│   └── local_parquet.py
├── writers/              # Writer工厂 (可扩展)
│   ├── local_csv.py
│   └── local_parquet.py
├── validations/          # Validator工厂 (可扩展)
│   ├── not_empty.py
│   ├── no_nulls.py
│   ├── freshness.py
│   └── unique_keys.py
├── context.py            # Context对象
├── core.py               # ETLStep基类
├── io.py                 # IO工厂入口
├── validators.py         # 校验工厂入口
└── process.py            # ETL流程编排器

example/                   # 示例项目
├── config/
│   └── sales_pipeline.yaml  # 配置文件
├── steps/                   # 用户定义的ETL步骤
│   ├── clean_data.py
│   └── aggregate_sales.py
├── data/                    # 数据目录
├── main.py                  # 入口脚本
└── demo.ipynb              # Jupyter开发示例
```

## 📖 使用方法

### 1. 定义ETL Step

继承`ETLStep`并实现`transform`方法：

```python
from etl_utils import ETLStep
import pandas as pd

class MyStep(ETLStep):
    def transform(self, inputs, context):
        df = inputs['input_data']
        # 你的转换逻辑
        df_result = df.copy()
        return {'output_data': df_result}
```

### 2. 配置YAML文件

```yaml
name: "my_pipeline"
global:
  run_date: "2023-10-27"

steps:
  - name: "my_step"
    class: "steps.my_step.MyStep"
    inputs:
      input_data:
        type: "local-csv"
        path: "data/input.csv"
        validations:
          - type: "not_empty"
            level: "error"
    outputs:
      output_data:
        type: "local-parquet"
        path: "data/output.parquet"
        mode: "overwrite"
```

### 3. 运行ETL流程

```python
from etl_utils import ETLProcess

process = ETLProcess("config/my_pipeline.yaml")
process.run()
```

## 🔧 扩展框架

### 添加新的 Reader (例如 HDFS CSV)

**1. 创建文件 `readers/hdfs_csv.py`:**

```python
from .base import BaseReader

class HDFSCSVReader(BaseReader):
    TYPE = "hdfs-csv"  # 配置中使用的类型名
    
    def read(self, config):
        path = config['path']
        # 你的HDFS读取逻辑
        return df
```

**2. 注册 (在 `readers/__init__.py` 中):**

```python
from .hdfs_csv import HDFSCSVReader
register_reader(HDFSCSVReader)
```

**3. 在配置中使用:**

```yaml
inputs:
  my_data:
    type: "hdfs-csv"  # 自动调用 HDFSCSVReader
    path: "/hdfs/path/data.csv"
```

就这么简单！✨  Writer和Validator的扩展方式完全相同。

## 📚 文档

- [项目结构详解](docs/PROJECT_STRUCTURE.md) - 完整目录结构
- [扩展指南](docs/EXTENSION_GUIDE.md) - 如何添加新组件
- [功能设计文档](docs/Functional_Design_Document.md) - 架构设计
- [需求文档](docs/Product_Requirement_Document.md) - 功能需求
- [重构总结](docs/REFACTORING_SUMMARY.md) - 工厂模式说明

## 💡 在 Jupyter 中开发

打开 `example/demo.ipynb` 查看完整的交互式开发示例：

```bash
jupyter notebook example/demo.ipynb
```

你可以：
- 单独测试每个Step的transform逻辑
- 使用模拟数据快速验证
- 可视化中间结果

## 🎯 设计优势

- **零侵入扩展**: 添加新功能不修改现有代码
- **工厂模式**: 自动注册和发现新组件
- **模块化**: 每个功能独立文件，易于维护
- **类型安全**: 编译时检查和运行时验证
- **Jupyter优化**: 交互式开发体验

## 📦 内置组件

### Readers (可扩展)
- `local-csv` - 本地CSV文件
- `local-parquet` - 本地Parquet文件
- `hdfs-csv` - HDFS CSV文件
- `hdfs-parquet` - HDFS Parquet文件
- `spark-hive` - Hive表 (支持HQL查询)

### Writers (可扩展)
- `local-csv` - 本地CSV文件 (支持overwrite/append)
- `local-parquet` - 本地Parquet文件 (支持overwrite/append)
- `hdfs-csv` - HDFS CSV文件
- `hdfs-parquet` - HDFS Parquet文件
- `spark-hive` - Hive表 (支持分区)

### Validators (可扩展)
- `not_empty` - 非空校验
- `no_nulls` - 空值校验
- `freshness` - 数据新鲜度校验
- `unique_keys` - 唯一性校验
- `duplicate_values` - 重复值校验 (检查特定字段)

## 🤝 贡献

欢迎提交新的Reader、Writer或Validator实现！

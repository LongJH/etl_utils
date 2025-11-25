# ETL Framework - 项目结构

## 完整目录结构

```
etl_utils/                                     # ETL框架根目录
│
├── docs/                                      # 文档目录
│   ├── Product_Requirement_Document.md       # 产品需求文档
│   ├── Functional_Design_Document.md         # 功能设计文档  
│   ├── EXTENSION_GUIDE.md                    # 扩展开发指南
│   ├── REFACTORING_SUMMARY.md                # 重构总结
│   └── PROJECT_STRUCTURE.md                  # 本文档
│
├── etl_utils/                                # 核心框架包 (嵌套结构)
│   ├── __init__.py                           # 包入口 (导出Context, ETLStep, ETLProcess)
│   │
│   ├── readers/                              # Reader工厂
│   │   ├── __init__.py                       # 自动注册器和get_reader()
│   │   ├── base.py                           # BaseReader基类
│   │   ├── local_csv.py                      # 本地CSV Reader
│   │   ├── local_parquet.py                  # 本地Parquet Reader
│   │   ├── hdfs_csv.py                       # HDFS CSV Reader
│   │   ├── hdfs_parquet.py                   # HDFS Parquet Reader
│   │   └── spark_hive.py                     # Spark Hive Reader (HQL查询)
│   │
│   ├── writers/                              # Writer工厂
│   │   ├── __init__.py                       # 自动注册器和get_writer()
│   │   ├── base.py                           # BaseWriter基类
│   │   ├── local_csv.py                      # 本地CSV Writer
│   │   ├── local_parquet.py                  # 本地Parquet Writer
│   │   ├── hdfs_csv.py                       # HDFS CSV Writer
│   │   ├── hdfs_parquet.py                   # HDFS Parquet Writer
│   │   └── spark_hive.py                     # Spark Hive Writer (分区支持)
│   │
│   ├── validations/                          # Validator工厂
│   │   ├── __init__.py                       # 自动注册器和get_validator()
│   │   ├── base.py                           # BaseValidator基类和ValidationError
│   │   ├── not_empty.py                      # 非空校验
│   │   ├── no_nulls.py                       # 空值校验
│   │   ├── freshness.py                      # 新鲜度校验
│   │   ├── unique_keys.py                    # 唯一性校验
│   │   └── duplicate_values.py               # 重复值校验
│   │
│   ├── context.py                            # Context类 - 全局状态管理
│   ├── core.py                               # ETLStep基类 - Step生命周期
│   ├── io.py                                 # IOHandler - IO工厂入口
│   ├── validators.py                         # Validator - 校验工厂入口
│   ├── process.py                            # ETLProcess - 流程编排器
│   └── logger.py                             # 日志配置
│
├── example/                                  # 示例项目
│   ├── config/
│   │   └── sales_pipeline.yaml              # ETL配置文件  
│   ├── steps/                                # 用户自定义Steps
│   │   ├── __init__.py
│   │   ├── clean_data.py                    # Step 1: 数据清洗
│   │   └── aggregate_sales.py               # Step 2: 数据聚合
│   ├── data/
│   │   ├── input/
│   │   │   └── raw_sales.csv                # 原始数据
│   │   └── output/                          # 输出目录
│   ├── main.py                              # 入口脚本 (本地执行)
│   ├── demo.ipynb                           # Jupyter开发示例
│   └── README.md                            # 示例说明
│
├── spark_submit.py                           # Spark-Submit入口脚本
├── requirements.txt                          # Python依赖
└── README.md                                # 项目主README
```

## 核心模块说明

### 1. 工厂模块 (Factory Pattern)

#### `readers/`
- **职责**: 数据读取
- **扩展方法**: 添加 `readers/new_reader.py`，继承 `BaseReader`
- **注册**: 在 `readers/__init__.py` 中 `register_reader(NewReader)`

#### `writers/`
- **职责**: 数据写入
- **扩展方法**: 添加 `writers/new_writer.py`，继承 `BaseWriter`
- **注册**: 在 `writers/__init__.py` 中 `register_writer(NewWriter)`

#### `validations/`
- **职责**: 数据质量校验
- **扩展方法**: 添加 `validations/new_validator.py`，继承 `BaseValidator`
- **注册**: 在 `validations/__init__.py` 中 `register_validator(NewValidator)`

### 2. 核心组件

- **`context.py`**: 管理全局变量和DataFrame缓存
- **`core.py`**: ETLStep基类，定义Step生命周期
- **`process.py`**: ETLProcess类，编排和运行多个Steps
- **`io.py`**: IOHandler统一接口，调用readers/writers
- **`validators.py`**: Validator统一接口，调用validations

### 3. 工作流

```
1. YAML配置 → ETLProcess.load_config()
2. ETLProcess → 动态加载Steps
3. For each Step:
   - IOHandler.read() → get_reader(type).read()
   - Validator.validate() → get_validator(type).validate()
   - Step.transform() → 用户逻辑
   - Validator.validate() → 校验输出
   - IOHandler.write() → get_writer(type).write()
4. Context → 管理数据流和变量
```

## 设计优势

### ✅ 可扩展性
- 添加新IO类型只需一个文件
- 无需修改核心代码
- 工厂自动注册新组件

### ✅ 可维护性
- 每个功能独立文件
- 清晰的模块划分
- 相对导入避免循环依赖

### ✅ 易用性
- YAML配置简单直观
- Jupyter友好
- 详细的注释和文档

### ✅ 灵活性
- 支持多输入/输出
- 内存缓存优化
- 校验级别可配置

## 快速开始

1. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

2. **运行示例**
   ```bash
   cd example
   python main.py
   ```

3. **Jupyter开发**
   ```bash
   jupyter notebook example/demo.ipynb
   ```

4. **添加自定义Reader**
   ```bash
   # 创建新文件
   vim readers/hdfs_csv.py
   
   # 注册
   # 在 readers/__init__.py 中添加:
   # from .hdfs_csv import HDFSCSVReader
   # register_reader(HDFSCSVReader)
   ```

## 文档

- 📖 [扩展指南](EXTENSION_GUIDE.md) - 如何添加新组件
- 📋 [功能设计](Functional_Design_Document.md) - 架构设计详解
- 📝 [需求文档](Product_Requirement_Document.md) - 完整需求列表
- 🎯 [重构总结](REFACTORING_SUMMARY.md) - 工厂模式重构说明

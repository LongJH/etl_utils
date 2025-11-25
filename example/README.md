# 示例项目 README

## 项目说明

这是一个使用 ETL Utils 框架构建的销售数据处理流程示例。

## 业务场景

处理原始销售记录，生成按产品聚合的销售报表。

### 数据流程

```
原始销售数据 (CSV)
    ↓
[Step 1: 数据清洗]
  - 移除空值
  - 过滤无效记录
  - 标准化格式
    ↓
清洗后数据 (Parquet)
    ↓
[Step 2: 销售聚合]
  - 按产品汇总
  - 计算指标
    ↓
销售汇总报表 (CSV)
```

## 快速运行

### 1. 安装依赖

```bash
cd ..
pip install -r requirements.txt
```

### 2. 运行完整流程

```bash
cd example
python main.py
```

### 3. 查看结果

输出文件位于 `data/output/`:
- `clean_sales.parquet` - 清洗后的销售数据
- `sales_summary_2023-10-27.csv` - 销售汇总报表

## 在 Jupyter 中开发

打开 `demo.ipynb` 查看完整的交互式开发示例。

```bash
jupyter notebook demo.ipynb
```

## 项目结构

```
example/
├── config/
│   └── sales_pipeline.yaml    # ETL配置文件
├── steps/
│   ├── clean_data.py          # 数据清洗步骤
│   └── aggregate_sales.py     # 数据聚合步骤
├── data/
│   ├── input/
│   │   └── raw_sales.csv      # 原始数据
│   └── output/                # 输出目录
├── main.py                    # 入口脚本
└── demo.ipynb                 # Jupyter示例
```

## 自定义开发

### 添加新的 ETL Step

1. 在 `steps/` 目录创建新的 Python 文件
2. 继承 `ETLStep` 并实现 `transform` 方法
3. 在 YAML 配置中引用新的 Step

示例:

```python
# steps/my_step.py
from etl_utils import ETLStep

class MyStep(ETLStep):
    def transform(self, inputs, context):
        df = inputs['my_input']
        # 你的逻辑
        return {'my_output': df}
```

```yaml
# config/sales_pipeline.yaml
steps:
  - name: "my_new_step"
    class: "steps.my_step.MyStep"
    inputs:
      my_input:
        type: "local-csv"
        path: "data/input.csv"
    outputs:
      my_output:
        type: "local-parquet"
        path: "data/output.parquet"
```

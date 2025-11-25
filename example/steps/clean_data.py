"""
示例 ETL Step 1: 清洗销售数据

功能:
- 读取原始销售数据
- 移除空值
- 过滤无效日期
- 标准化产品名称
"""

import pandas as pd
from etl_utils import ETLStep


class CleanDataStep(ETLStep):
    """
    数据清洗步骤
    
    输入:
    - raw_sales: 原始销售数据CSV
    
    输出:
    - clean_sales: 清洗后的销售数据
    """
    
    def transform(self, inputs, context):
        """
        执行数据清洗逻辑
        
        Args:
            inputs: 输入数据字典，包含 'raw_sales'
            context: 上下文对象
            
        Returns:
            输出数据字典，包含 'clean_sales'
        """
        # 获取输入数据
        df = inputs['raw_sales'].copy()
        
        print(f"原始数据: {len(df)} 行")
        
        # 1. 移除完全空的行
        df = df.dropna(how='all')
        
        # 2. 移除关键字段为空的行
        df = df.dropna(subset=['order_id', 'product', 'quantity', 'price'])
        
        # 3. 确保数值字段为正数
        df = df[df['quantity'] > 0]
        df = df[df['price'] > 0]
        
        # 4. 标准化产品名称（去除首尾空格，转为标题格式）
        df['product'] = df['product'].str.strip().str.title()
        
        # 5. 确保日期格式正确
        df['order_date'] = pd.to_datetime(df['order_date'], errors='coerce')
        df = df.dropna(subset=['order_date'])
        
        # 6. 添加计算字段：总金额
        df['total_amount'] = df['quantity'] * df['price']
        
        print(f"清洗后数据: {len(df)} 行")
        
        return {'clean_sales': df}

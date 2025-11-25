"""
示例 ETL Step 2: 聚合销售数据

功能:
- 按产品聚合销售数据
- 计算总销量、总金额、平均价格
- 生成销售报表
"""

import pandas as pd
from etl_utils import ETLStep


class AggregateSalesStep(ETLStep):
    """
    销售数据聚合步骤
    
    输入:
    - clean_sales: 清洗后的销售数据
    
    输出:
    - sales_summary: 按产品聚合的销售汇总
    """
    
    def transform(self, inputs, context):
        """
        执行数据聚合逻辑
        
        Args:
            inputs: 输入数据字典，包含 'clean_sales'
            context: 上下文对象
            
        Returns:
            输出数据字典，包含 'sales_summary'
        """
        # 获取输入数据
        df = inputs['clean_sales'].copy()
        
        print(f"聚合 {len(df)} 行数据...")
        
        # 按产品聚合
        summary = df.groupby('product').agg({
            'quantity': 'sum',          # 总销量
            'total_amount': 'sum',      # 总金额
            'price': 'mean',            # 平均价格
            'order_id': 'count'         # 订单数
        }).reset_index()
        
        # 重命名列
        summary.columns = [
            'product',
            'total_quantity',
            'total_revenue',
            'avg_price',
            'order_count'
        ]
        
        # 四舍五入
        summary['avg_price'] = summary['avg_price'].round(2)
        summary['total_revenue'] = summary['total_revenue'].round(2)
        
        # 按总金额降序排序
        summary = summary.sort_values('total_revenue', ascending=False)
        
        # 添加运行日期（从context获取）
        run_date = context.get_variable('run_date', 'unknown')
        summary['report_date'] = run_date
        
        print(f"生成汇总报表: {len(summary)} 个产品")
        print("\n前5名产品:")
        print(summary.head())
        
        return {'sales_summary': summary}

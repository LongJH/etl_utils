"""
ETL Pipeline 入口脚本

运行整个销售数据处理流程
"""

import sys
from pathlib import Path

# 添加父目录到路径，以便导入 etl_utils
sys.path.insert(0, str(Path(__file__).parent.parent))

from etl_utils import ETLProcess


def main():
    """
    主函数：运行ETL流程
    """
    # 配置文件路径 (相对于此脚本的位置)
    script_dir = Path(__file__).parent
    config_path = script_dir / "config" / "sales_pipeline.yaml"
    
    print("="*60)
    print("启动销售数据ETL流程")
    print("="*60)
    
    # 创建并运行ETL流程
    process = ETLProcess(str(config_path))
    process.run()
    
    print("\n流程执行完成！")
    print(f"输出文件位于: {script_dir}/data/output/")


if __name__ == "__main__":
    main()

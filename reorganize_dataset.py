"""
FGSD2021数据集重组脚本
将混合的图片和标签文件分离到不同的文件夹中

原始结构:
- train/ (图片和标签混在一起)
- val/ (图片和标签混在一起)

目标结构:
- images/
  - train/
  - val/
- labels/
  - train/
  - val/
"""

import os
import shutil
from pathlib import Path

# 配置
DATASET_ROOT = r"D:/CV_ship/DataSets/FGSD2021/FGSD2021"  # 修改为你的数据集路径
OUTPUT_ROOT = r"D:/CV_ship/DataSets/FGSD2021_reorganized"  # 输出路径

# 图片和标签的扩展名
IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp', '.tif', '.tiff'}
LABEL_EXTENSIONS = {'.txt', '.xml', '.json'}

def create_directory_structure(output_root):
    """创建目标文件夹结构"""
    directories = [
        os.path.join(output_root, 'images', 'train'),
        os.path.join(output_root, 'images', 'val'),
        os.path.join(output_root, 'labels', 'train'),
        os.path.join(output_root, 'labels', 'val')
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"创建目录: {directory}")

def reorganize_files(dataset_root, output_root, split='train'):
    """
    重新组织文件
    
    Args:
        dataset_root: 原始数据集根目录
        output_root: 输出根目录
        split: 数据集划分 ('train' 或 'val')
    """
    source_dir = os.path.join(dataset_root, split)
    
    if not os.path.exists(source_dir):
        print(f"警告: 源目录不存在: {source_dir}")
        return
    
    image_count = 0
    label_count = 0
    
    # 遍历源目录中的所有文件
    for filename in os.listdir(source_dir):
        source_path = os.path.join(source_dir, filename)
        
        # 跳过目录
        if os.path.isdir(source_path):
            continue
        
        # 获取文件扩展名
        _, ext = os.path.splitext(filename)
        ext_lower = ext.lower()
        
        # 判断是图片还是标签
        if ext_lower in IMAGE_EXTENSIONS:
            dest_dir = os.path.join(output_root, 'images', split)
            dest_path = os.path.join(dest_dir, filename)
            shutil.copy2(source_path, dest_path)
            image_count += 1
            
        elif ext_lower in LABEL_EXTENSIONS:
            dest_dir = os.path.join(output_root, 'labels', split)
            dest_path = os.path.join(dest_dir, filename)
            shutil.copy2(source_path, dest_path)
            label_count += 1
        else:
            print(f"未知文件类型: {filename}")
    
    print(f"\n{split} 集处理完成:")
    print(f"  - 图片: {image_count} 个")
    print(f"  - 标签: {label_count} 个")

def main():
    """主函数"""
    print("=" * 60)
    print("FGSD2021 数据集重组工具")
    print("=" * 60)
    
    # 检查源目录是否存在
    if not os.path.exists(DATASET_ROOT):
        print(f"错误: 数据集路径不存在: {DATASET_ROOT}")
        print("请修改脚本中的 DATASET_ROOT 变量为正确的路径")
        return
    
    print(f"\n源目录: {DATASET_ROOT}")
    print(f"目标目录: {OUTPUT_ROOT}")
    print()
    
    # 创建目标文件夹结构
    print("创建目标文件夹结构...")
    create_directory_structure(OUTPUT_ROOT)
    print()
    
    # 处理 train 和 val 数据集
    print("开始重组文件...")
    reorganize_files(DATASET_ROOT, OUTPUT_ROOT, 'train')
    reorganize_files(DATASET_ROOT, OUTPUT_ROOT, 'val')
    
    print("\n" + "=" * 60)
    print("数据集重组完成！")
    print(f"新数据集位置: {OUTPUT_ROOT}")
    print("=" * 60)
    
    # 显示目录结构
    print("\n新的目录结构:")
    for root, dirs, files in os.walk(OUTPUT_ROOT):
        level = root.replace(OUTPUT_ROOT, '').count(os.sep)
        indent = ' ' * 2 * level
        print(f'{indent}{os.path.basename(root)}/')
        subindent = ' ' * 2 * (level + 1)
        # 只显示文件数量，不显示具体文件名
        if files:
            print(f'{subindent}({len(files)} 个文件)')

if __name__ == "__main__":
    main()

"""
将FGSD2021的XML标签转换为YOLO OBB格式
XML格式: 旋转边界框 (cx, cy, w, h, angle)
YOLO OBB格式: class_index x1 y1 x2 y2 x3 y3 x4 y4 (归一化, 顺时针)
"""

import os
import xml.etree.ElementTree as ET
import math
from pathlib import Path

# 配置
LABEL_ROOT = r"D:/CV_ship/DataSets/FGSD2021_reorganized/labels/train"
OUTPUT_ROOT = r"D:/CV_ship/DataSets/train"

# 类别映射 - 根据你的实际类别修改
CLASS_MAPPING = {
    '其他': 0,
    '航空母舰': 1,
    '战列舰': 2,
    '巡洋舰': 3,
    '驱逐舰': 4,
    '护卫舰': 5,
    '其它': 0,  # 可能的不同写法
}

def rotate_point(x, y, cx, cy, angle):
    """
    旋转点坐标
    
    Args:
        x, y: 原始点坐标
        cx, cy: 旋转中心
        angle: 旋转角度（弧度）
    
    Returns:
        旋转后的坐标 (x_new, y_new)
    """
    cos_a = math.cos(angle)
    sin_a = math.sin(angle)
    
    # 平移到原点
    x_temp = x - cx
    y_temp = y - cy
    
    # 旋转
    x_new = x_temp * cos_a - y_temp * sin_a
    y_new = x_temp * sin_a + y_temp * cos_a
    
    # 平移回去
    x_new += cx
    y_new += cy
    
    return x_new, y_new

def robndbox_to_corners(cx, cy, w, h, angle):
    """
    将旋转边界框转换为四个顶点坐标（顺时针）
    
    Args:
        cx, cy: 中心点坐标
        w, h: 宽度和高度
        angle: 旋转角度（弧度）
    
    Returns:
        四个顶点坐标列表 [(x1,y1), (x2,y2), (x3,y3), (x4,y4)]
    """
    # 计算未旋转的四个角点（相对于中心点）
    half_w = w / 2.0
    half_h = h / 2.0
    
    # 四个角点（顺时针：左上、右上、右下、左下）
    corners = [
        (-half_w, -half_h),  # 左上
        (half_w, -half_h),   # 右上
        (half_w, half_h),    # 右下
        (-half_w, half_h)    # 左下
    ]
    
    # 旋转每个角点
    rotated_corners = []
    for corner_x, corner_y in corners:
        x_new, y_new = rotate_point(corner_x, corner_y, 0, 0, angle)
        rotated_corners.append((cx + x_new, cy + y_new))
    
    return rotated_corners

def parse_xml(xml_path):
    """
    解析XML文件，提取标注信息
    
    Returns:
        (image_width, image_height, objects)
        objects: list of (class_name, cx, cy, w, h, angle)
    """
    tree = ET.parse(xml_path)
    root = tree.getroot()
    
    # 获取图像尺寸
    size = root.find('size')
    img_width = int(size.find('width').text)
    img_height = int(size.find('height').text)
    
    # 提取所有目标
    objects = []
    for obj in root.findall('object'):
        class_name = obj.find('name').text
        robndbox = obj.find('robndbox')
        
        cx = float(robndbox.find('cx').text)
        cy = float(robndbox.find('cy').text)
        w = float(robndbox.find('w').text)
        h = float(robndbox.find('h').text)
        angle = float(robndbox.find('angle').text)
        
        objects.append((class_name, cx, cy, w, h, angle))
    
    return img_width, img_height, objects

def convert_xml_to_yolo_obb(xml_path, output_path):
    """
    将XML文件转换为YOLO OBB格式的txt文件
    """
    try:
        img_width, img_height, objects = parse_xml(xml_path)
        
        with open(output_path, 'w') as f:
            for class_name, cx, cy, w, h, angle in objects:
                # 获取类别索引
                class_id = CLASS_MAPPING.get(class_name, 0)
                
                # 转换为四个顶点坐标
                corners = robndbox_to_corners(cx, cy, w, h, angle)
                
                # 归一化坐标到[0, 1]
                normalized_corners = []
                for x, y in corners:
                    norm_x = x / img_width
                    norm_y = y / img_height
                    # 确保在[0, 1]范围内
                    norm_x = max(0.0, min(1.0, norm_x))
                    norm_y = max(0.0, min(1.0, norm_y))
                    normalized_corners.extend([norm_x, norm_y])
                
                # 写入文件：class_id x1 y1 x2 y2 x3 y3 x4 y4
                line = f"{class_id} " + " ".join(f"{coord:.6f}" for coord in normalized_corners)
                f.write(line + '\n')
        
        return True
    except Exception as e:
        print(f"错误处理文件 {xml_path}: {str(e)}")
        return False

def process_split(label_root, output_root, split='train'):
    """
    处理一个数据集划分（train或val）
    
    Args:
        label_root: 标签根目录
        output_root: 输出根目录
        split: 'train' 或 'val'
    """
    xml_dir = os.path.join(label_root, split)
    output_dir = os.path.join(output_root, split)
    
    if not os.path.exists(xml_dir):
        print(f"警告: 目录不存在: {xml_dir}")
        return
    
    # 确保输出目录存在
    os.makedirs(output_dir, exist_ok=True)
    
    # 获取所有XML文件
    xml_files = [f for f in os.listdir(xml_dir) if f.endswith('.xml')]
    
    print(f"\n处理 {split} 集...")
    print(f"找到 {len(xml_files)} 个XML文件")
    
    success_count = 0
    for xml_file in xml_files:
        xml_path = os.path.join(xml_dir, xml_file)
        
        # 生成对应的txt文件名
        txt_file = os.path.splitext(xml_file)[0] + '.txt'
        output_path = os.path.join(output_dir, txt_file)
        
        if convert_xml_to_yolo_obb(xml_path, output_path):
            success_count += 1
    
    print(f"成功转换: {success_count}/{len(xml_files)} 个文件")

def main():
    """主函数"""
    print("=" * 60)
    print("XML to YOLO OBB 格式转换工具")
    print("=" * 60)
    
    print(f"\n标签目录: {LABEL_ROOT}")
    print(f"输出目录: {OUTPUT_ROOT}")
    
    print("\n类别映射:")
    for class_name, class_id in CLASS_MAPPING.items():
        print(f"  {class_name} -> {class_id}")
    
    # 处理train和val
    process_split(LABEL_ROOT, OUTPUT_ROOT, 'train')
    process_split(LABEL_ROOT, OUTPUT_ROOT, 'val')
    
    print("\n" + "=" * 60)
    print("转换完成！")
    print("=" * 60)

if __name__ == "__main__":
    main()

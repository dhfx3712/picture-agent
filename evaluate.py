#!/usr/bin/env python3
"""
摄影构图评测统一入口
流程：
1. 接收前端传入图片路径
2. 大模型输出检测结果到detection_result.json
3. 调用分析逻辑，返回结构化结果
"""

import json
import sys
from main import PhotoCompositionAgent

def evaluate_image(image_path, detection_json=None):
    """
    评测图片构图
    :param image_path: 图片路径
    :param detection_json: 大模型输出的检测结果json，不传则从文件读取
    :return: 评测结果字典
    """
    agent = PhotoCompositionAgent()
    result = agent.analyze_image(image_path, detection_json)
    return result

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python evaluate.py /path/to/image.jpg")
        sys.exit(1)
    
    image_path = sys.argv[1]
    result = evaluate_image(image_path)
    print(json.dumps(result, ensure_ascii=False, indent=2))

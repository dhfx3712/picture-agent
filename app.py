#!/usr/bin/env python3
"""
摄影构图评测后端服务
"""

import json
import requests
from flask import Flask, request, jsonify
from main import PhotoCompositionAgent
from model_config import MODEL_CONFIG

app = Flask(__name__)

def detect_objects(img_base64):
    """调用大模型API检测图片中的主体/前景/背景"""
    messages = [
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": MODEL_CONFIG["prompt"]
                },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/jpeg;base64,{img_base64}"
                    }
                }
            ]
        }
    ]
    payload = {
        "model": MODEL_CONFIG["model_name"],
        "messages": messages,
        "stream": False
    }
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {MODEL_CONFIG['api_key']}"
    }
    response = requests.post(MODEL_CONFIG["api_base"], json=payload, headers=headers, timeout=60)
    response.raise_for_status()
    result = response.json()
    content = result["choices"][0]["message"]["content"]
    # 解析JSON输出
    try:
        detections = json.loads(content)
        if isinstance(detections, dict) and "boxes" in detections:
            detections = detections["boxes"]
        return detections
    except:
        # 如果大模型输出有markdown代码块，尝试提取
        import re
        match = re.search(r'```json\n(.*?)\n```', content, re.DOTALL)
        if match:
            content = match.group(1)
            detections = json.loads(content)
            if isinstance(detections, dict) and "boxes" in detections:
                detections = detections["boxes"]
            return detections
        raise Exception(f"无法解析大模型输出的JSON: {content}")

@app.route('/api/evaluate', methods=['POST'])
def evaluate():
    try:
        file = request.files['image']
        if not file:
            return jsonify({"code": 400, "msg": "no file"})
        # 保存到临时文件
        import tempfile
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.jpg')
        temp_file.write(file.read())
        temp_file.close()
        
        # 分析图片，自动缩放并生成base64
        agent = PhotoCompositionAgent()
        # 先让agent处理图片，得到base64
        # agent.analyze_image内部会自动缩放和生成base64
        # 先读图片生成base64
        import cv2
        import base64
        img = cv2.imread(temp_file.name)
        max_side = 1024
        h, w = img.shape[:2]
        if max(w, h) > max_side:
            scale = max_side / max(w, h)
            new_w = int(w * scale)
            new_h = int(h * scale)
            img = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA)
        _, buffer = cv2.imencode('.jpg', img)
        img_base64 = base64.b64encode(buffer).decode('utf-8')

        # 调用大模型检测主体
        detections = detect_objects(img_base64)
        # 调用构图分析
        result = agent.analyze_image(temp_file.name, detections)
        return jsonify({
            "code": 200,
            "data": result
        })
    except Exception as e:
        return jsonify({"code": 500, "msg": str(e)})

@app.route('/')
def index():
    with open('./static/index.html', 'r', encoding='utf-8') as f:
        return f.read()
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

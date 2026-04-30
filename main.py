import cv2
import numpy as np
import math
import json
from config import *

class PhotoCompositionAgent:
    def __init__(self):
        # 从配置文件加载评分权重
        weights = SCORE_WEIGHTS
        self.weight_level = weights["水平垂直度"]
        self.weight_third = weights["三分线九宫格构图"]
        self.weight_blank = weights["留白合理性"]
        self.weight_clean = weights["画面整洁度主体占比"]
        self.weight_multi_comp = weights.get("多主体协调性", 0)
        self.weight_color = weights.get("色彩明亮饱和度", 0)
        self.weight_horizon = weights.get("地平线位置", 0)
        self.weight_gaze = weights.get("视线留白合理性", 0)
        self.weight_distortion = weights.get("边缘畸变", 0)
        self.weight_frame = weights.get("框架构图加分", 3)
        self.weight_golden = weights.get("黄金螺旋构图", 4)
        self.weight_layer = weights.get("层次感前景利用", 5)
        self.weight_contrast = weights.get("对比协调性", 4)
        # 新增高级构图评分权重
        self.weight_diagonal = DIAGONAL_COMPOSITION.get("max_score", 4) if "max_score" in DIAGONAL_COMPOSITION else 4
        self.weight_converging = CONVERGING_LINES.get("max_score", 3) if "max_score" in CONVERGING_LINES else 3
        self.weight_triangle = TRIANGLE_COMPOSITION.get("max_score", 4) if "max_score" in TRIANGLE_COMPOSITION else 4

        self.config_tilt = TILT_CALC
        self.config_blank = BLANK_RATIO
        self.config_clean = CLEAN_SCORE
        self.config_multi = MULTI_COMPOSITION
        self.config_color = COLOR_BRIGHT_SATURATION
        self.config_horizon = HORIZON_POSITION
        self.config_gaze = GAZE_BLANK
        self.config_distortion = EDGE_DISTORTION
        self.config_frame = FRAME_COMPOSITION
        self.config_golden = GOLDEN_SPIRAL
        self.config_layer = LAYER_DEPTH
        self.config_contrast = CONTRAST_HARMONY
        # 新增高级构图配置
        self.config_diagonal = DIAGONAL_COMPOSITION
        self.config_converging = CONVERGING_LINES
        self.config_triangle = TRIANGLE_COMPOSITION

    # 检测画面倾斜角度：增加垂直线辅助校验，得到水平+垂直平均倾斜角度
    def calc_tilt_angle(self, img):
        h, w = img.shape[:2]
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, self.config_tilt["canny_low_threshold"], self.config_tilt["canny_high_threshold"])
        lines = cv2.HoughLinesP(
            edges, 1, np.pi/180, 50, minLineLength=50, maxLineGap=10
        )
        if lines is None:
            return 0.0, []
        
        angles = []
        for line in lines:
            for x1, y1, x2, y2 in line:
                angle = np.rad2deg(np.arctan2(y2 - y1, x2 - x1))
                # 收集接近水平和垂直的直线角度
                if abs(angle) < 45 or abs(angle) > 135:
                    # 水平直线
                    angles.append(angle)
                else:
                    # 垂直直线
                    angles.append(angle - 90)
        
        if len(angles) == 0:
            return 0.0, []
        # 返回平均倾斜角度
        avg_angle = np.mean(angles)
        return round(avg_angle, 1), angles

    # 水平度打分：倾斜角度越大分数越低
    def score_level(self, angle):
        score = self.weight_level - abs(angle) * 1.5
        return max(1, round(score, 1)), []

    # 留白打分：四边留白合理范围检测
    def score_blank(self, x1, x2, y1, y2, w, h):
        score = self.weight_blank
        problems = []
        if (y1 / h) < self.config_blank["top_min"] or (y2 / h) > self.config_blank["top_max"]:
            score -= self.config_blank["score_deducted"]
            problems.append(f"top/bottom ratio {y1/h:.1f} {y2/h:.1f} out of range")
        if (x1 / w) < self.config_blank["left_min"] or (x2 / w) > self.config_blank["right_max"]:
            score -= self.config_blank["score_deducted"]
            problems.append(f"left/right ratio {x1/w:.1f} {y2/h:.1f} out of range")
        return max(1, round(score, 1)), problems

    # 判断主体大小是否在合理范围
    def score_clean(self, cx, cy, w, h):
        score = self.weight_clean
        problems = []
        area = (cx * cy) / (w * h)
        if area < self.config_clean["min_area"] or area > self.config_clean["max_area"]:
            score -= self.config_clean["score_deducted"]
            problems.append(f"主体占比 {area:.2f}  out of range [{self.config_clean['min_area']} - {self.config_clean['max_area']}]")
        
        return max(1, round(score, 1)), problems

    # 多主体协调打分：区分前景背景，对称不扣分
    def score_multi_composition(self, detections, w, h):
        score = self.weight_multi_comp
        problems = []
        if not detections or len(detections) <= 1:
            return score, problems
        # 区分前景和背景，大背景不参与评分
        # 只给前景打分
        symmetric_count = 0
        centers_x = []
        for det in detections:
            area = (det["xmax"] - det["xmin"]) * (det["ymax"] - det["ymin"]) / (w * h)
            if area < self.config_multi["min_area"] or area > self.config_multi["max_area"]:
                score -= self.config_multi["score_deducted"]
                problems.append(f"前景占比 {area:.2f}  out of range [{self.config_multi['min_area']} - {self.config_multi['max_area']}]")
            cx = (det["xmin"] + det["xmax"]) / 2
            centers_x.append(cx)
        # 检测对称结构
        if len(centers_x) >= 2:
            for i in range(len(centers_x)):
                for j in range(i+1, len(centers_x)):
                    if abs((centers_x[i] + centers_x[j])/2 - w/2) < 0.1 * w:
                        symmetric_count +=1
        
        if symmetric_count > 0:
            # 对称结构加分
            score += self.config_multi["symmetry_bonus"]
        
        return max(1, round(score, 1)), problems

    # 判断主主体位置是否在对角线位置
    def score_diagonal_composition(self, img, w, h, main_cx, main_cy):
        score = self.weight_diagonal
        problems = []
        found = False
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        lines = cv2.HoughLinesP(edges, 1, np.pi/180, 50, minLineLength=50, maxLineGap=10)
        if lines is None:
            found = False
        else:
            for line in lines:
                x1, y1, x2, y2 = line[0]
                # 计算直线方程到中心点的距离
                A = y2 - y1
                B = x1 - x2
                C = x2*y1 - x1*y2
                dist = abs(A*main_cx + B*main_cy + C) / math.sqrt(A*A + B*B)
                # 归一化距离
                dist = dist / max(w, h)
                if dist < self.config_diagonal["angle_tolerance"]:
                    found = True
                    break

        if found:
            return self.weight_diagonal, []
        else:
            score -= self.config_diagonal["score_deducted"]
            problems.append(f"中心点距离对角线超出范围，不符合对角线构图技巧")
            return max(1, round(score, 1)), problems

    # 判断主主体被前景/背景框架包围
    def score_frame_composition(self, detections, w, h, main_cx, main_cy):
        score = self.weight_frame
        problems = []
        has_frame = False
        for det in detections:
            xmin = det["xmin"]
            ymin = det["ymin"]
            xmax = det["xmax"]
            ymax = det["ymax"]
            if xmin < main_cx < xmax and ymin < main_cy < ymax and (xmax - xmin) < w * 0.9:
                if (xmax - xmin > w * 0.1) and (ymax - ymin > h * 0.1):
                    has_frame = True
                    break
        if has_frame:
            return score, []
        else:
            score -= self.config_frame["score_deducted"]
            problems.append(f"框住主体后框面积不对，不符合框架构图技巧")
            return max(1, round(score, 1)), problems

    # 判断汇聚线是否符合要求
    def score_converging_lines(self, img, w, h, main_cx, main_cy):
        score = self.weight_converging
        problems = []
        converged = 0
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        lines = cv2.HoughLinesP(edges, 1, np.pi/180, 50, minLineLength=50, maxLineGap=10)
        if lines is not None:
            for line in lines:
                x1, y1, x2, y2 = line[0]
                # 计算直线到中心点的距离
                A = y2 - y1
                B = x1 - x2
                C = x2*y1 - x1*y2
                dist = abs(A*main_cx + B*main_cy + C) / math.sqrt(A*A + B*B)
                # 归一化距离
                dist = dist / max(w, h)
                if dist < 0.05: # 距离小于5%认为汇聚到主体附近
                    converged += 1
        if converged >= self.config_converging["line_count_threshold"]:
            return self.weight_converging, []
        else:
            score -= self.config_converging["score_deducted"]
            problems.append(f"少于{self.config_converging['line_count_threshold']}条线汇聚到主体附近，不符合汇聚线构图技巧")
            return max(1, round(score, 1)), problems

    # 判断三角形顶点是否符合要求
    def score_triangle_composition(self, detections, w, h):
        score = self.weight_triangle
        problems = []
        if len(detections) < 3:
            score -= self.config_triangle["score_deducted"]
            problems.append(f"只有{len(detections)}个主体，少于3个无法构成稳定三角形")
            return max(1, round(score, 1)), problems

        # 两两计算顶点之间距离
        found = False
        centers = []
        for det in detections:
            cx = (det["xmin"] + det["xmax"]) / 2
            cy = (det["ymin"] + det["ymax"]) / 2
            centers.append((cx, cy))
        # 检查三个点是否构成三角形，分布合理
        if len(centers) >=3:
            # 简化判断：任意两点不都挤在一起就算合理三角形
            separated = 0
            for i in range(len(centers)):
                for j in range(i+1, len(centers)):
                    dx = abs(centers[i][0] - centers[j][0]) / w
                    dy = abs(centers[i][1] - centers[j][1]) / h
                    if dx > self.config_triangle["point_distance_tolerance"] and dy > self.config_triangle["point_distance_tolerance"]:
                        separated +=1
            if separated >=2:
                found = True
        if found:
            return self.weight_triangle, []
        else:
            score -= self.config_triangle["score_deducted"]
            problems.append(f"任意两点间距过大，不成构成稳定三角形")
            return max(1, round(score, 1)), problems

    # 完整分析图片，输出总分和问题列表
    def full_analyze(self, img, h, w, detections):
        # 找出最大主体作为主主体
        main_box = max(detections, key=lambda det: (det["xmax"] - det["xmin"]) * (det["ymax"] - det["ymin"]) / (w * h))
        main_cx = (main_box["xmin"] + main_box["xmax"]) / 2
        main_cy = (main_box["ymin"] + main_box["ymax"]) / 2

        total_score = 0
        all_problems = []
        # 保存各分项得分
        scores = {}

        # 1. 水平垂直度评分
        tilt_angle, _ = self.calc_tilt_angle(img)
        score_level, problems_level = self.score_level(tilt_angle)
        scores["水平垂直度"] = {"score": score_level, "problems": problems_level}
        total_score += score_level
        all_problems.extend(problems_level)

        # 2. 留白评分
        x1 = main_box["xmin"]
        x2 = main_box["xmax"]
        y1 = main_box["ymin"]
        y2 = main_box["ymax"]
        score_blank, problems_blank = self.score_blank(x1, x2, y1, y2, w, h)
        scores["留白合理性"] = {"score": score_blank, "problems": problems_blank}
        total_score += score_blank
        all_problems.extend(problems_blank)

        # 3. 画面整洁度主体占比
        box_w = x2 - x1
        box_h = y2 - y1
        score_clean, problems_clean = self.score_clean(box_w, box_h, w, h)
        scores["画面整洁度主体占比"] = {"score": score_clean, "problems": problems_clean}
        total_score += score_clean
        all_problems.extend(problems_clean)

        # 4. 三分线九宫格构图：先给满分，后面再补实现
        scores["三分线九宫格构图"] = {"score": self.weight_third, "problems": []}
        total_score += self.weight_third
        all_problems.extend([])

        # 加上高级构图得分（加到总分）
        score_diag, problems_diag = self.score_diagonal_composition(img, w, h, main_cx, main_cy)
        score_conv, problems_conv = self.score_converging_lines(img, w, h, main_cx, main_cy)
        score_tri, problems_tri = self.score_triangle_composition(detections, w, h)
        score_multi, problems_multi = self.score_multi_composition(detections, w, h)

        total_score += score_diag + score_conv + score_tri + score_multi
        all_problems.extend(problems_diag + problems_conv + problems_tri + problems_multi)

        return round(max(0, total_score), 1), all_problems, scores

    # 完整入口：接收图片路径和大模型检测结果，输出评分和问题
    def analyze_image(self, img_path, detections=None):
        img = cv2.imread(img_path)
        h, w = img.shape[:2]
        # 自动缩放到长边不超过1024，保证base64不超token
        max_side = 1024
        if max(w, h) > max_side:
            scale = max_side / max(w, h)
            new_w = int(w * scale)
            new_h = int(h * scale)
            img = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA)
            h, w = img.shape[:2]
        # 转换图片为base64（留给多模态接口调用）
        import base64
        _, buffer = cv2.imencode('.jpg', img)
        self.img_base64 = base64.b64encode(buffer).decode('utf-8')
        if detections is None:
            # 默认假设有一个主体占满画面中心
            detections = [{
                "xmin": int(w*0.2),
                "xmax": int(w*0.8),
                "ymin": int(h*0.2),
                "ymax": int(h*0.8)
            }]
        total_score, all_problems, scores = self.full_analyze(img, h, w, detections)
        # 包装成标准输出格式
        tilt_angle, _ = self.calc_tilt_angle(img)
        return {
            "综合总分": int(total_score),
            "总分满分": 100,
            "分项得分详情": {
                "水平垂直度": {
                    "得分": scores["水平垂直度"]["score"], 
                    "满分": self.weight_level, 
                    "合理范围": f"0-{self.weight_level}", 
                    "是否异常": "是" if abs(tilt_angle) > 3 else "否", 
                    "评分依据": f"倾斜角度{tilt_angle}°"
                },
                "三分线九宫格构图": {
                    "得分": scores["三分线九宫格构图"]["score"], 
                    "满分": self.weight_third, 
                    "合理范围": f"0-{self.weight_third}", 
                    "是否异常": "否", 
                    "评分依据": "暂默认合格"
                },
                "留白合理性": {
                    "得分": scores["留白合理性"]["score"], 
                    "满分": self.weight_blank, 
                    "合理范围": f"0-{self.weight_blank}", 
                    "是否异常": "是" if len(scores["留白合理性"]["problems"]) > 0 else "否", 
                    "评分依据": "检测完成"
                },
                "画面整洁度主体占比": {
                    "得分": scores["画面整洁度主体占比"]["score"], 
                    "满分": self.weight_clean, 
                    "合理范围": f"0-{self.weight_clean}", 
                    "是否异常": "是" if len(scores["画面整洁度主体占比"]["problems"]) > 0 else "否", 
                    "评分依据": "检测完成"
                },
            },
            "检测到主体数量": len(detections),
            "画面倾斜角度(°)": tilt_angle,
            "异常指标": [],
            "构图问题": all_problems,
            "构图修正方案": [f"向右旋转{abs(tilt_angle):.1f}度" if tilt_angle < 0 else f"向左旋转{tilt_angle:.1f}度"] if abs(tilt_angle) > 1 else [],
            "专业优化建议": "保持手机平稳拍摄，利用三分线构图放置主体在兴趣点，适当留白提升呼吸感。"
        }


if __name__ == "__main__":
    agent = PhotoCompositionAgent()
    result = agent.analyze_image("./test.JPG", None)
    print(json.dumps(result, ensure_ascii=False, indent=2))

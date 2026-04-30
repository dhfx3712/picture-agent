#!/usr/bin/env python3
# 构图评测系统配置文件
# 所有可调整参数都在这里，方便修改配置不需要改动主逻辑

# 评分权重配置
SCORE_WEIGHTS = {
    "水平垂直度": 18,
    "三分线九宫格构图": 20,
    "留白合理性": 12,
    "画面整洁度主体占比": 10,
    "多主体协调性": 5,
    "色彩明亮饱和度": 6,
    "地平线位置": 4,
    "视线留白合理性": 4,
    "边缘畸变": 4,
    "框架构图加分": 3,
    "黄金螺旋构图": 4,
    "层次感前景利用": 5,
    "对比协调性": 4
}

# 倾斜角度计算配置
TILT_CALC = {
    "hough_min_line_length": 80,      # Hough变换最小直线长度
    "hough_max_line_gap": 10,         # Hough变换最大直线间隙
    "max_horizontal_deviation": 30,   # 水平直线最大y偏差
    "max_vertical_deviation": 30,     # 垂直直线最大x偏差
    "canny_low_threshold": 50,        # Canny边缘检测低阈值
    "canny_high_threshold": 150       # Canny边缘检测高阈值
}

# 留白比例合理范围配置
BLANK_RATIO = {
    "top_min": 0.08,      # 顶部最小留白比例
    "top_max": 0.4,       # 顶部最大留白比例
    "bottom_min": 0.08,   # 底部最小留白比例
    "bottom_max": 0.45,   # 底部最大留白比例
    "left_min": 0.08,     # 左侧最小留白比例
    "left_max": 0.45,     # 左侧最大留白比例
    "right_min": 0.08,    # 右侧最小留白比例
    "right_max": 0.45,    # 右侧最大留白比例
    "score_deducted": 7,      # 单方向留白失衡扣分
    "score_deduct_unbalance": 7,      # 单方向留白失衡扣分
    "score_deduct_seriously": 4      # 严重失衡额外扣分
}

# 画面整洁度评分配置
CLEAN_SCORE = {
    "min_area": 0.2,
    "max_area": 0.75,
    "score_deducted": 5,
    "min主体占比": 0.2,
    "max主体占比": 0.75,
    "over_size_deduct": 5,
    "under_size_deduct": 5,
    "edge_noise_deduct": 8
}

# 多主体选择权重配置
MULTI_OBJECT = {
    "面积权重": 0.6,
    "置信度权重": 0.4
}

# 多主体构图协调性评分配置
MULTI_COMPOSITION = {
    "enable": True,               # 是否启用多主体评分
    "max_score": 5,               # 多主体协调性满分（从原画面整洁度分配）
    "min_area": 0.05,             # 最小前景占比
    "max_area": 0.3,              # 最大前景占比
    "score_deducted": 2,          # 占比不合理扣分
    "min_spacing_ratio": 0.1,     # 主体之间最小间距比例
    "overlap_ratio_threshold": 0.5,  # 重叠面积超过小主体面积的50%才扣分，轻微重叠营造层次感是合理的
    "overlap_penalty": 3,         # 严重重叠扣分
    "unbalanced_penalty": 2,       # 主体分布失衡扣分（都挤在同一侧）
    "symmetry_bonus": 2,          # 对称分布加分
    "symmetry_tolerance": 0.1     # 对称位置偏差容忍度
}

# 色彩亮度饱和度评分配置
COLOR_BRIGHT_SATURATION = {
    "enable": True,
    "max_score": 8,
    "brightness_min": 40,         # 最低合理亮度值(0-255)
    "brightness_max": 200,        # 最高合理亮度值
    "contrast_min": 30,           # 最低合理对比度
    "saturation_min": 30,         # 最低合理饱和度
    "saturation_max": 200,        # 最高合理饱和度
    "over_exposure_deduct": 3,    # 过曝扣分
    "under_exposure_deduct": 3,   # 欠曝扣分
    "low_contrast_deduct": 2,      # 低对比度扣分
    "low_saturation_deduct": 2,   # 饱和度太低扣分
    "high_saturation_deduct": 2   # 饱和度太高扣分
}

# 地平线位置评分配置（风景照片）
HORIZON_POSITION = {
    "enable": True,
    "max_score": 5,
    "detect_from_lines": True,     # 是否从直线检测地平线
    "tolerance": 0.1,             # 偏离三分线 tolerance
    "off_center_deduct": 3        # 偏离三分线扣分
}

# 人像视线留白评分配置
# 参考《手机摄影高手真经》：人像拍摄要给视线方向预留足够留白，不要让脸部贴边框
GAZE_BLANK = {
    "enable": True,
    "max_score": 4,
    "min_blank_ratio": 0.15,      # 视线方向最小留白比例（相对于画面宽度）
    "no_blank_deduct": 3          # 留白不足扣分
}

# 边缘畸变检测配置
EDGE_DISTORTION = {
    "enable": True,
    "max_score": 4,
    "min_deviation_threshold": 10, # 边缘直线最大偏差角度
    "serious_distortion_deduct": 4  # 严重畸变扣分
}

# 框架构图评分
FRAME_COMPOSITION = {
    "enable": True,
    "max_score": 3,
    "score_deducted": 3,         # 没找到框架扣分
    "frame_overlap_threshold": 0.8,  # 框住主体比例阈值
    "bonus_score": 3                # 找到框架加分
}

# 黄金螺旋构图评分
GOLDEN_SPIRAL = {
    "enable": True,
    "max_score": 4,
    "distance_tolerance": 0.15,    # 中心距离容忍度
    "full_score_distance": 0.05,    # 满分距离阈值
}

# 层次感前景利用评分
LAYER_DEPTH = {
    "enable": True,
    "max_score": 5,
    "min_foreground_ratio": 0.05,   # 最小前景占比
    "max_foreground_ratio": 0.35,   # 最大前景占比
}

# 对比协调性评分（明暗/色彩对比）
CONTRAST_HARMONY = {
    "enable": True,
    "max_score": 4,
    "min_contrast": 20,              # 最低明暗对比度
    "max_contrast": 80,              # 最高明暗对比度
}

# 对角线构图评分
DIAGONAL_COMPOSITION = {
    "enable": True,
    "max_score": 4,
    "score_deducted": 2,         # 不符合扣分
    "angle_tolerance": 0.15,     # 中心点距离对角线容忍度（比例）
}

# 汇聚线构图评分
CONVERGING_LINES = {
    "enable": True,
    "max_score": 4,
    "score_deducted": 2,         # 不符合扣分
    "line_count_threshold": 2,  # 至少需要几条汇聚线
}

# 三角形构图评分
TRIANGLE_COMPOSITION = {
    "enable": True,
    "max_score": 4,
    "score_deducted": 2,         # 不符合扣分
    "point_distance_tolerance": 0.15,  # 点间距比例容忍度
}




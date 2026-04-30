        # 计算评分依据说明
        def get_score_reason(name, score, full, reasonable_min):
            cfg_info = {
                "对比协调性": f"合理范围 {self.config_contrast['min_contrast']}-{self.config_contrast['max_contrast']}",
                "层次感前景利用": f"合理范围前景占比 {self.config_layer['min_foreground_ratio']}-{self.config_layer['max_foreground_ratio']}",
            }
            reasons_ok = {
                "水平垂直度": f"倾斜角度在可接受范围内，合理范围得分 ≥ {reasonable_min}",
                "三分线九宫格构图": f"主体位置接近三分线交点，合理范围得分 ≥ {reasonable_min}",
                "留白合理性": f"四边留白比例都在合理范围内，合理范围得分 ≥ {reasonable_min}",
                "画面整洁度主体占比": f"主体占比在合理范围内，合理范围得分 ≥ {reasonable_min}",
                "多主体协调性": f"前景主体重叠和分布都合理，合理范围得分 ≥ {reasonable_min}",
                "色彩明亮饱和度": f"亮度对比度饱和度都在合理范围内，合理范围得分 ≥ {reasonable_min}",
                "地平线位置": f"地平线位置接近三分线，合理范围得分 ≥ {reasonable_min}",
                "视线留白合理性": f"视线方向留白充足，合理范围得分 ≥ {reasonable_min}",
                "边缘畸变": f"边缘畸变程度在可接受范围内，合理范围得分 ≥ {reasonable_min}",
                "框架构图加分": f"检测到有效框架包围主体，合理范围得分 ≥ {reasonable_min}",
                "黄金螺旋构图": f"主体中心接近黄金螺旋落点，合理范围得分 ≥ {reasonable_min}",
                "层次感前景利用": f"检测到合适大小的前景，层次清晰，{cfg_info.get(name, '')}，合理范围得分 ≥ {reasonable_min}",
                "对比协调性": f"明暗对比度在合理范围内，{cfg_info.get(name, '')}，合理范围得分 ≥ {reasonable_min}",
            }
            if score >= reasonable_min:
                return reasons_ok.get(name, f"符合要求，合理范围得分 ≥ {reasonable_min}")
            else:
                reasons_bad = {
                    "水平垂直度": f"倾斜角度过大，合理范围得分 ≥ {reasonable_min}",
                    "三分线九宫格构图": f"主体偏离三分线交点较远，合理范围得分 ≥ {reasonable_min}",
                    "留白合理性": f"多个方向留白比例超出合理范围，合理范围得分 ≥ {reasonable_min}",
                    "画面整洁度主体占比": f"主体占比不合理，过大或过小，合理范围得分 ≥ {reasonable_min}",
                    "多主体协调性": f"多个前景主体严重重叠或分布失衡，合理范围得分 ≥ {reasonable_min}",
                    "色彩明亮饱和度": f"亮度/对比度/饱和度超出合理范围，合理范围得分 ≥ {reasonable_min}",
                    "地平线位置": f"地平线偏离三分线位置，合理范围得分 ≥ {reasonable_min}",
                    "视线留白合理性": f"视线方向留白不足，合理范围得分 ≥ {reasonable_min}",
                    "边缘畸变": f"边缘直线畸变明显，合理范围得分 ≥ {reasonable_min}",
                    "框架构图加分": f"未检测到有效框架包围主体，合理范围得分 ≥ {reasonable_min}",
                    "黄金螺旋构图": f"主体中心偏离黄金螺旋落点较远，合理范围得分 ≥ {reasonable_min}",
                    "层次感前景利用": f"未检测到合适大小的前景，{cfg_info.get(name, '')}，合理范围得分 ≥ {reasonable_min}",
                    "对比协调性": f"明暗对比度不在合理范围，{cfg_info.get(name, '')}，合理范围得分 ≥ {reasonable_min}",
                }
                return reasons_bad.get(name, f"得分低于合理阈值，合理范围得分 ≥ {reasonable_min}")

        detail_scores = {}
        for name, score in [
            ("水平垂直度", s_level),
            ("三分线九宫格构图", s_third),
            ("留白合理性", s_blank),
            ("画面整洁度主体占比", s_clean),
            ("多主体协调性", s_multi_comp),
            ("色彩明亮饱和度", s_color),
            ("地平线位置", s_horizon),
            ("视线留白合理性", s_gaze),
            ("边缘畸变", s_distortion),
            ("框架构图加分", s_frame),
            ("黄金螺旋构图", s_golden),
            ("层次感前景利用", s_layer),
            ("对比协调性", s_contrast)
        ]:
            full = full_scores[name]
            reasonable_min = full * 0.5  # 合理范围为满分50%以上
            detail_scores[name] = {
                "得分": float(score),
                "满分": float(full),
                "合理范围": f"{float(reasonable_min)}-{float(full)}",
                "是否异常": "是" if score < reasonable_min else "否",
                "评分依据": get_score_reason(name, score, full, reasonable_min)
            }

        # 收集异常指标
        abnormal_items = [name for name, item in detail_scores.items() if item["是否异常"] == "是"]

        return {
            "综合总分": total,
            "总分满分": 100,
            "分项得分详情": detail_scores,
            "异常指标": abnormal_items,
            "检测到主体数量": len(yolo_detections),
            "画面倾斜角度(°)": round(angle,1),
            "构图问题": problems,
            "构图修正方案": fix_plan,
            "专业优化建议": suggest + " 拍摄风景时尽量将地平线放在三分线位置，可让画面更协调；边缘畸变明显时可以通过镜头校正或者后期修正。一般得分低于满分一半即为指标异常，需要针对性调整。"
        }

if __name__ == "__main__":
    agent = PhotoCompositionAgent()
    # 替换为你的图片路径
    result = agent.analyze_image("./test.JPG")
    for k,v in result.items():
        print(f"{k}：{v}")

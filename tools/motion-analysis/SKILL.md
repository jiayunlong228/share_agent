---
name: motion-analysis
description: 分析健身视频中的深蹲动作：统计次数、评估下蹲深度与躯干前倾，并给出改进建议。当用户提供健身/深蹲视频并想了解动作次数或动作质量时使用。
---

# 动作分析（深蹲）

## 何时使用

用户给出一个本地视频文件（深蹲训练录像），希望得到：动作次数、每次下蹲深度是否标准、姿态改进建议。

## 使用方法

1. 确认依赖已安装（缺失时先安装）：

   ```bash
   pip install mediapipe opencv-python
   ```

2. 运行分析脚本（脚本与本文件同目录）：

   ```bash
   python3 analyze.py <视频路径> --json report.json
   ```

3. 读取输出（stdout 摘要或 report.json），向用户解读：
   - `squat_reps`：总次数；`good_depth_reps`：蹲到标准深度（膝角 ≤ 90°）的次数
   - `rep_min_knee_angles`：每次动作的最低膝角，角度越小蹲得越深
   - `avg_back_angle`：平均躯干-大腿夹角，小于 45° 说明上身前倾过大

## 注意事项

- 视频需侧面拍摄、全身入镜，脚本使用右侧髋/膝/踝关键点
- 目前仅支持深蹲；用户问其他动作时如实说明暂不支持

#!/usr/bin/env python3
"""动作分析：读取一段视频，基于 MediaPipe Pose 输出深蹲计数与关节角度反馈。

用法：
    python3 analyze.py workout.mp4
    python3 analyze.py workout.mp4 --json report.json

依赖：
    pip install mediapipe opencv-python
"""

import argparse
import json
import math
import sys

try:
    import cv2
    import mediapipe as mp
except ImportError:
    print("缺少依赖，请先安装：pip install mediapipe opencv-python", file=sys.stderr)
    sys.exit(1)

# MediaPipe Pose 关键点索引
HIP, KNEE, ANKLE, SHOULDER = 24, 26, 28, 12  # 右侧

SQUAT_DOWN_ANGLE = 100  # 膝角小于该值视为蹲下
SQUAT_UP_ANGLE = 160    # 膝角大于该值视为站起
DEPTH_GOOD_ANGLE = 90   # 蹲到该深度视为标准


def angle(a, b, c):
    """三点夹角（度），b 为顶点。"""
    ba = (a[0] - b[0], a[1] - b[1])
    bc = (c[0] - b[0], c[1] - b[1])
    dot = ba[0] * bc[0] + ba[1] * bc[1]
    norm = math.hypot(*ba) * math.hypot(*bc)
    if norm == 0:
        return 180.0
    return math.degrees(math.acos(max(-1.0, min(1.0, dot / norm))))


def analyze(video_path):
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"无法打开视频：{video_path}", file=sys.stderr)
        sys.exit(1)

    pose = mp.solutions.pose.Pose(model_complexity=1)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30

    reps = 0
    state = "up"  # up / down
    min_knee_angle_this_rep = 180.0
    rep_depths = []
    back_angles = []
    frame_idx = 0

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frame_idx += 1

        result = pose.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        if not result.pose_landmarks:
            continue
        lm = result.pose_landmarks.landmark
        pts = {i: (lm[i].x, lm[i].y) for i in (HIP, KNEE, ANKLE, SHOULDER)}
        if any(lm[i].visibility < 0.5 for i in (HIP, KNEE, ANKLE)):
            continue

        knee_angle = angle(pts[HIP], pts[KNEE], pts[ANKLE])
        back_angles.append(angle(pts[SHOULDER], pts[HIP], pts[KNEE]))
        min_knee_angle_this_rep = min(min_knee_angle_this_rep, knee_angle)

        if state == "up" and knee_angle < SQUAT_DOWN_ANGLE:
            state = "down"
        elif state == "down" and knee_angle > SQUAT_UP_ANGLE:
            state = "up"
            reps += 1
            rep_depths.append(min_knee_angle_this_rep)
            min_knee_angle_this_rep = 180.0

    cap.release()
    pose.close()

    good_depth = sum(1 for d in rep_depths if d <= DEPTH_GOOD_ANGLE)
    return {
        "video": video_path,
        "duration_sec": round(frame_idx / fps, 1),
        "squat_reps": reps,
        "good_depth_reps": good_depth,
        "rep_min_knee_angles": [round(d, 1) for d in rep_depths],
        "avg_back_angle": round(sum(back_angles) / len(back_angles), 1) if back_angles else None,
    }


def print_report(report):
    print(f"视频：{report['video']}（{report['duration_sec']} 秒）")
    print(f"深蹲次数：{report['squat_reps']}，其中蹲到标准深度（膝角 ≤ {DEPTH_GOOD_ANGLE}°）：{report['good_depth_reps']} 次")
    if report["rep_min_knee_angles"]:
        print(f"每次最低膝角：{report['rep_min_knee_angles']}")
    if report["avg_back_angle"] is not None:
        print(f"平均躯干-大腿夹角：{report['avg_back_angle']}°")
        if report["avg_back_angle"] < 45:
            print("提示：上身前倾较大，注意挺胸、收紧核心")
    if report["squat_reps"] and report["good_depth_reps"] < report["squat_reps"]:
        print("提示：部分动作深度不足，试着蹲到大腿与地面平行")


def main():
    parser = argparse.ArgumentParser(description="视频动作分析（深蹲）")
    parser.add_argument("video", help="视频文件路径")
    parser.add_argument("--json", metavar="FILE", help="把结果另存为 JSON")
    args = parser.parse_args()

    report = analyze(args.video)
    print_report(report)
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        print(f"报告已保存：{args.json}")


if __name__ == "__main__":
    main()

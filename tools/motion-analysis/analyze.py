#!/usr/bin/env python3
"""动作分析：抽取视频帧交给多模态 AI 模型（默认 gpt-5.6），输出动作识别与质量反馈。

用法：
    python3 analyze.py workout.mp4
    python3 analyze.py workout.mp4 --json report.json
    python3 analyze.py workout.mp4 --model gpt-5.6 --fps 2 --max-frames 30

依赖与配置：
    pip install openai opencv-python
    export OPENAI_API_KEY=sk-...
    # 可选：OPENAI_BASE_URL 指向任意 OpenAI 兼容服务
"""

import argparse
import base64
import json
import os
import sys

try:
    import cv2
    from openai import OpenAI
except ImportError:
    print("缺少依赖，请先安装：pip install openai opencv-python", file=sys.stderr)
    sys.exit(1)

DEFAULT_MODEL = "gpt-5.6"

PROMPT = """\
你是一名专业健身教练。下面是从一段训练视频中按时间顺序均匀抽取的 {n} 帧画面，视频总长约 {duration} 秒。

请完成：
1. 识别视频中的动作类型（深蹲、俯卧撑、开合跳等；无法识别时如实说明）
2. 统计完整动作次数（注意帧是抽样的，按动作相位变化推断）
3. 评估动作质量：下蹲/下压深度是否到位、躯干姿态、关节位置等
4. 给出 1-3 条具体的改进建议

只返回 JSON（不要包含其他文字），结构如下：
{{
  "exercise": "动作类型",
  "reps": 次数（整数，无法判断则为 null）,
  "good_form_reps": 动作标准的次数（整数，无法判断则为 null）,
  "form_issues": ["发现的问题，每条一句话"],
  "suggestions": ["改进建议，每条一句话"],
  "summary": "一句话总结"
}}"""


def extract_frames(video_path, sample_fps, max_frames, max_side=768):
    """按 sample_fps 均匀抽帧，返回 (JPEG bytes 列表, 视频时长秒)。"""
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"无法打开视频：{video_path}", file=sys.stderr)
        sys.exit(1)

    video_fps = cap.get(cv2.CAP_PROP_FPS) or 30
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = total / video_fps if total else 0

    step = max(1, round(video_fps / sample_fps))
    indices = list(range(0, total, step))
    if len(indices) > max_frames:  # 超出上限时在全片范围内均匀重采样
        indices = [indices[i * len(indices) // max_frames] for i in range(max_frames)]

    frames = []
    for idx in indices:
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ok, frame = cap.read()
        if not ok:
            continue
        h, w = frame.shape[:2]
        scale = max_side / max(h, w)
        if scale < 1:
            frame = cv2.resize(frame, (int(w * scale), int(h * scale)))
        ok, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
        if ok:
            frames.append(buf.tobytes())
    cap.release()

    if not frames:
        print("未能从视频中抽取到任何帧", file=sys.stderr)
        sys.exit(1)
    return frames, round(duration, 1)


def analyze(video_path, model, sample_fps, max_frames):
    if not os.environ.get("OPENAI_API_KEY"):
        print("请先设置 OPENAI_API_KEY 环境变量", file=sys.stderr)
        sys.exit(1)

    frames, duration = extract_frames(video_path, sample_fps, max_frames)
    print(f"已抽取 {len(frames)} 帧，交给 {model} 分析……", file=sys.stderr)

    content = [{"type": "text", "text": PROMPT.format(n=len(frames), duration=duration)}]
    for jpeg in frames:
        b64 = base64.b64encode(jpeg).decode()
        content.append({
            "type": "image_url",
            "image_url": {"url": f"data:image/jpeg;base64,{b64}", "detail": "low"},
        })

    client = OpenAI()
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": content}],
        response_format={"type": "json_object"},
    )
    report = json.loads(response.choices[0].message.content)
    report["video"] = video_path
    report["duration_sec"] = duration
    report["model"] = model
    report["frames_analyzed"] = len(frames)
    return report


def print_report(report):
    print(f"视频：{report['video']}（{report['duration_sec']} 秒，抽 {report['frames_analyzed']} 帧，模型 {report['model']}）")
    print(f"动作类型:{report.get('exercise', '未识别')}")
    reps = report.get("reps")
    if reps is not None:
        good = report.get("good_form_reps")
        print(f"完成次数：{reps}" + (f"，其中动作标准：{good} 次" if good is not None else ""))
    for issue in report.get("form_issues") or []:
        print(f"问题：{issue}")
    for tip in report.get("suggestions") or []:
        print(f"建议：{tip}")
    if report.get("summary"):
        print(f"总结：{report['summary']}")


def main():
    parser = argparse.ArgumentParser(description="视频动作分析（多模态 AI 模型）")
    parser.add_argument("video", help="视频文件路径")
    parser.add_argument("--model", default=DEFAULT_MODEL, help=f"模型名（默认 {DEFAULT_MODEL}）")
    parser.add_argument("--fps", type=float, default=2.0, help="抽帧频率，帧/秒（默认 2）")
    parser.add_argument("--max-frames", type=int, default=30, help="最多送入模型的帧数（默认 30）")
    parser.add_argument("--json", metavar="FILE", help="把结果另存为 JSON")
    args = parser.parse_args()

    report = analyze(args.video, args.model, args.fps, args.max_frames)
    print_report(report)
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        print(f"报告已保存：{args.json}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""高尔夫动作分析：抽取视频帧交给多模态 AI 模型，识别挥杆类型、分类计数并评估技术细节。

两种后端：
    codex  本地 Codex CLI 客户端（默认；ChatGPT 账号登录，无需 API key）
    api    OpenAI 兼容 API（模型 gpt-5.6，需要 OPENAI_API_KEY）

用法：
    python3 analyze.py swing.mp4
    python3 analyze.py swing.mp4 --backend api
    python3 analyze.py swing.mp4 --json --fps 3 --max-frames 40

依赖：
    pip install opencv-python
    api 后端另需：pip install openai && export OPENAI_API_KEY=sk-...
    codex 后端另需：已安装并登录 codex CLI（npm install -g @openai/codex && codex login）
"""

import argparse
import base64
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    import cv2
except ImportError:
    print("缺少依赖，请先安装：pip install opencv-python", file=sys.stderr)
    sys.exit(1)

DEFAULT_API_MODEL = "gpt-5.6"

SCORE_KEYS = [
    ("setup", "站位准备"),
    ("backswing", "上杆转体"),
    ("tempo", "下杆节奏"),
    ("impact", "击球姿态"),
    ("finish", "收杆平衡"),
]

PROMPT = """\
你是一名专业高尔夫教练。下面是从一段高尔夫训练视频中按时间顺序均匀抽取的 {n} 帧画面，视频总长约 {duration} 秒。
各帧对应的时间点（秒）依次为：{timestamps}

{hand_hint}

请完成一份详细的分析报告：
1. 识别挥杆动作类型：一号木/球道木全挥杆、铁杆全挥杆、劈起（pitch）、切杆（chip）、沙坑球、推杆等；按类型统计完整挥杆次数（帧是抽样的，按站位-上杆-下杆-收杆的动作相位变化推断），并为每类挥杆给出一句质量点评
2. 对五个技术维度分别打分（1-10 的整数）：站位准备（握杆、站姿宽度、脊柱角度、瞄准）、上杆转体（转肩幅度、重心控制、挥杆平面、顶点位置）、下杆节奏（转换是否从容、下肢先启动、节奏比例）、击球姿态（重心前移、身体前倾保持、手在球前）、收杆平衡（重心完全转移、身体面向目标、收杆稳定）
3. 给出综合评分（1-10）和水平估计（如：入门 / 高差点约 25+ / 中差点约 15 / 低差点约 8 以内 / 职业水准）
4. 列出 1-3 个做得好的亮点（strengths），2-5 个技术问题（form_issues）
5. 挑出 2-4 个关键时刻（key_moments）：引用上面给出的时间点，说明该时刻画面中值得注意的动作细节（好或坏都可以）
6. 给出 1-3 条改进建议（suggestions，按优先级排序）
7. 开出训练处方（drills）：1-3 个针对性练习，每个包含名称、做法、建议练习量

只返回 JSON（不要包含其他文字），结构如下：
{{
  "handedness": "left 或 right（球员左打/右打）",
  "shots": [{{"type": "挥杆类型", "count": 次数, "quality": "一句质量点评"}}],
  "scores": {{"setup": 分, "backswing": 分, "tempo": 分, "impact": 分, "finish": 分}},
  "overall_score": 综合分,
  "level_estimate": "水平估计",
  "strengths": ["亮点，每条一句话"],
  "form_issues": ["问题，每条一句话"],
  "key_moments": [{{"time_sec": 时间点数字, "observation": "该时刻的观察"}}],
  "suggestions": ["建议，每条一句话"],
  "drills": [{{"name": "练习名", "how": "做法", "volume": "练习量"}}],
  "summary": "一句话总结"
}}"""


def extract_frames(video_path, sample_fps, max_frames, max_side=768):
    """按 sample_fps 均匀抽帧，返回 (JPEG bytes 列表, 时间戳列表, 视频时长秒)。"""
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

    frames, timestamps = [], []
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
            timestamps.append(round(idx / video_fps, 1))
    cap.release()

    if not frames:
        print("未能从视频中抽取到任何帧", file=sys.stderr)
        sys.exit(1)
    return frames, timestamps, round(duration, 1)


def parse_json_reply(text):
    """从模型回复中提取 JSON 对象（容忍 JSON 前后混有说明文字或代码块标记）。"""
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        print("未能从模型回复中解析出 JSON，原始回复：", file=sys.stderr)
        print(text, file=sys.stderr)
        sys.exit(1)
    return json.loads(match.group(0))


def run_api_backend(frames, prompt, model):
    try:
        from openai import OpenAI
    except ImportError:
        print("api 后端需要 openai 库：pip install openai", file=sys.stderr)
        sys.exit(1)
    if not os.environ.get("OPENAI_API_KEY"):
        print("api 后端需要 OPENAI_API_KEY 环境变量；或改用默认的 codex 后端走本地客户端", file=sys.stderr)
        sys.exit(1)

    content = [{"type": "text", "text": prompt}]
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
    return json.loads(response.choices[0].message.content)


def run_codex_backend(frames, prompt, model):
    if shutil.which("codex") is None:
        print(
            "codex 后端需要 Codex CLI：npm install -g @openai/codex，然后 codex login 用 ChatGPT 账号登录",
            file=sys.stderr,
        )
        sys.exit(1)

    with tempfile.TemporaryDirectory(prefix="golf-analysis-") as tmp:
        cmd = ["codex", "exec", "--skip-git-repo-check"]
        if model:
            cmd += ["-m", model]
        paths = []
        for i, jpeg in enumerate(frames):
            path = Path(tmp) / f"frame-{i:03d}.jpg"
            path.write_bytes(jpeg)
            paths.append(str(path))
        # -i 是可变参数，图片用逗号连接一次传入；提示词走 stdin，避免被 -i 吞掉
        cmd += ["-i", ",".join(paths)]

        result = subprocess.run(cmd, input=prompt, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"codex 调用失败：{result.stderr.strip() or result.stdout.strip()}", file=sys.stderr)
            sys.exit(1)
        return parse_json_reply(result.stdout)


HAND_HINTS = {
    "left": "已知信息：球员为左打（左手球具）。所有关于左/右的动作描述、问题和建议都必须以左打为前提（上杆转体、重心转移方向与右打相反）。",
    "right": "已知信息：球员为右打。所有关于左/右的动作描述、问题和建议都必须以右打为前提。",
    None: "请先仔细判断球员是左打还是右打（注意视频可能存在镜像翻转，可通过文字、场景细节辅助判断），"
          "在 JSON 的 handedness 字段返回你的判断；所有关于左/右的描述必须与该判断一致，不要默认球员是右打。",
}


def analyze(video_path, backend, model, sample_fps, max_frames, hand=None):
    frames, timestamps, duration = extract_frames(video_path, sample_fps, max_frames)
    label = model or ("codex 默认模型" if backend == "codex" else DEFAULT_API_MODEL)
    print(f"已抽取 {len(frames)} 帧，通过 {backend} 后端交给 {label} 分析……", file=sys.stderr)

    prompt = PROMPT.format(
        n=len(frames),
        duration=duration,
        timestamps=", ".join(str(t) for t in timestamps),
        hand_hint=HAND_HINTS[hand],
    )
    if backend == "codex":
        report = run_codex_backend(frames, prompt, model)
    else:
        report = run_api_backend(frames, prompt, model or DEFAULT_API_MODEL)

    if hand:
        report["handedness"] = hand
    report["video"] = video_path
    report["duration_sec"] = duration
    report["backend"] = backend
    report["model"] = model or (None if backend == "codex" else DEFAULT_API_MODEL)
    report["frames_analyzed"] = len(frames)
    return report


def fmt_time(sec):
    try:
        sec = float(sec)
    except (TypeError, ValueError):
        return str(sec)
    return f"{int(sec // 60)}:{sec % 60:04.1f}"


def score_bar(score):
    try:
        n = max(0, min(10, round(float(score))))
    except (TypeError, ValueError):
        return " ?/10"
    return "▓" * n + "░" * (10 - n) + f" {n}/10"


def print_report(report):
    model_label = report["model"] or "codex 默认模型"
    line = "─" * 46

    print(line)
    print("⛳ 高尔夫动作分析报告")
    print(line)
    print(f"视频：{report['video']}")
    print(f"时长 {report['duration_sec']} 秒 · 抽 {report['frames_analyzed']} 帧 · {report['backend']}/{model_label}")

    overall = report.get("overall_score")
    level = report.get("level_estimate")
    hand = {"left": "左打", "right": "右打"}.get(report.get("handedness"))
    if overall is not None or level or hand:
        parts = []
        if overall is not None:
            parts.append(f"综合评分 {overall}/10")
        if level:
            parts.append(f"水平估计：{level}")
        if hand:
            parts.append(hand)
        print("\n" + "  ".join(parts))

    shots = [s for s in (report.get("shots") or []) if s.get("count")]
    if shots:
        total = sum(s.get("count") or 0 for s in shots)
        print(f"\n【挥杆统计】共 {total} 次")
        for s in shots:
            note = f"  —— {s['quality']}" if s.get("quality") else ""
            print(f"  {s.get('type', '未知')} × {s.get('count', '?')}{note}")

    scores = report.get("scores") or {}
    if scores:
        print("\n【技术评分】")
        for key, label in SCORE_KEYS:
            if key in scores:
                print(f"  {label:　<4}  {score_bar(scores[key])}")

    if report.get("strengths"):
        print("\n【亮点】")
        for s in report["strengths"]:
            print(f"  ✓ {s}")

    if report.get("form_issues"):
        print("\n【问题】")
        for issue in report["form_issues"]:
            print(f"  ✗ {issue}")

    if report.get("key_moments"):
        print("\n【关键时刻】（可拖动视频进度条对照回看）")
        for m in report["key_moments"]:
            print(f"  [{fmt_time(m.get('time_sec'))}] {m.get('observation', '')}")

    if report.get("suggestions"):
        print("\n【改进建议】")
        for i, tip in enumerate(report["suggestions"], 1):
            print(f"  {i}. {tip}")

    if report.get("drills"):
        print("\n【训练处方】")
        for d in report["drills"]:
            volume = f"（{d['volume']}）" if d.get("volume") else ""
            print(f"  · {d.get('name', '练习')}{volume}")
            if d.get("how"):
                print(f"    {d['how']}")

    if report.get("summary"):
        print(f"\n{line}")
        print(f"总结：{report['summary']}")
    print(line)


def main():
    parser = argparse.ArgumentParser(description="高尔夫动作分析（多模态 AI 模型）")
    parser.add_argument("video", nargs="?", help="视频文件路径")
    parser.add_argument(
        "--render",
        metavar="REPORT_JSON",
        help="不重新分析，直接渲染一份已保存的 report.json",
    )
    parser.add_argument(
        "--backend",
        choices=["api", "codex"],
        default="codex",
        help="codex = 本地 Codex CLI 客户端（默认）；api = OpenAI 兼容接口（需 API key）",
    )
    parser.add_argument("--model", help=f"模型名（api 后端默认 {DEFAULT_API_MODEL}；codex 后端默认用客户端自身配置）")
    parser.add_argument(
        "--hand",
        choices=["left", "right"],
        help="左打/右打；不指定时由模型自行判断（左打球员建议显式传 left，避免模型的右打默认偏见）",
    )
    parser.add_argument("--fps", type=float, default=3.0, help="抽帧频率，帧/秒（默认 3；下杆极快，想看细节可调到 5-6）")
    parser.add_argument("--max-frames", type=int, default=40, help="最多送入模型的帧数（默认 40）")
    parser.add_argument(
        "--json",
        metavar="FILE",
        nargs="?",
        const=True,
        help="把结果另存为 JSON；不带路径时存到视频同目录（<视频名>.report.json）",
    )
    args = parser.parse_args()

    if args.render:
        with open(args.render, encoding="utf-8") as f:
            print_report(json.load(f))
        return
    if not args.video:
        parser.error("需要视频路径；或用 --render <report.json> 渲染已有报告")

    report = analyze(args.video, args.backend, args.model, args.fps, args.max_frames, hand=args.hand)
    print_report(report)
    if args.json:
        json_path = Path(args.video).with_suffix(".report.json") if args.json is True else Path(args.json)
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        print(f"报告已保存：{json_path}")


if __name__ == "__main__":
    main()

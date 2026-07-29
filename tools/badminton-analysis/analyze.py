#!/usr/bin/env python3
"""羽毛球动作分析：抽取视频帧交给多模态 AI 模型，识别击球类型、分类计数并评估技术细节。

两种后端：
    codex  本地 Codex CLI 客户端（默认；ChatGPT 账号登录，无需 API key）
    api    OpenAI 兼容 API（模型 gpt-5.6，需要 OPENAI_API_KEY）

用法：
    python3 analyze.py rally.mp4
    python3 analyze.py rally.mp4 --backend api
    python3 analyze.py rally.mp4 --json report.json --fps 3 --max-frames 40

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

PROMPT = """\
你是一名专业羽毛球教练。下面是从一段羽毛球训练视频中按时间顺序均匀抽取的 {n} 帧画面，视频总长约 {duration} 秒。

请完成：
1. 识别视频中出现的击球动作类型：高远球、杀球、吊球、平抽挡、挑球、网前搓放、发球（正手/反手）等；无法识别时如实说明
2. 按类型统计完整击球次数（注意帧是抽样的，按架拍-引拍-击球的动作相位变化推断）
3. 评估技术细节：
   - 握拍与发力：是否正确的正/反手握拍、手腕手指发力还是大臂僵硬发力
   - 架拍与转体：后场击球前是否及时架拍、侧身转体是否充分
   - 击球点：是否在最高点、身体前上方
   - 步法：启动垫步、并步/交叉步到位、击球后是否回中
4. 给出 1-3 条最值得优先改进的建议

只返回 JSON（不要包含其他文字），结构如下：
{{
  "shots": [{{"type": "击球类型", "count": 次数}}],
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

    with tempfile.TemporaryDirectory(prefix="badminton-analysis-") as tmp:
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


def analyze(video_path, backend, model, sample_fps, max_frames):
    frames, duration = extract_frames(video_path, sample_fps, max_frames)
    label = model or ("codex 默认模型" if backend == "codex" else DEFAULT_API_MODEL)
    print(f"已抽取 {len(frames)} 帧，通过 {backend} 后端交给 {label} 分析……", file=sys.stderr)

    prompt = PROMPT.format(n=len(frames), duration=duration)
    if backend == "codex":
        report = run_codex_backend(frames, prompt, model)
    else:
        report = run_api_backend(frames, prompt, model or DEFAULT_API_MODEL)

    report["video"] = video_path
    report["duration_sec"] = duration
    report["backend"] = backend
    report["model"] = model or (None if backend == "codex" else DEFAULT_API_MODEL)
    report["frames_analyzed"] = len(frames)
    return report


def print_report(report):
    model_label = report["model"] or "codex 默认模型"
    print(f"视频：{report['video']}（{report['duration_sec']} 秒，抽 {report['frames_analyzed']} 帧，{report['backend']}/{model_label}）")
    shots = report.get("shots") or []
    if shots:
        total = sum(s.get("count") or 0 for s in shots)
        print(f"击球统计（共 {total} 次）：")
        for s in shots:
            print(f"  {s.get('type', '未知')}：{s.get('count', '?')} 次")
    for issue in report.get("form_issues") or []:
        print(f"问题：{issue}")
    for tip in report.get("suggestions") or []:
        print(f"建议：{tip}")
    if report.get("summary"):
        print(f"总结：{report['summary']}")


def main():
    parser = argparse.ArgumentParser(description="羽毛球动作分析（多模态 AI 模型）")
    parser.add_argument("video", help="视频文件路径")
    parser.add_argument(
        "--backend",
        choices=["api", "codex"],
        default="codex",
        help="codex = 本地 Codex CLI 客户端（默认）；api = OpenAI 兼容接口（需 API key）",
    )
    parser.add_argument("--model", help=f"模型名（api 后端默认 {DEFAULT_API_MODEL}；codex 后端默认用客户端自身配置）")
    parser.add_argument("--fps", type=float, default=3.0, help="抽帧频率，帧/秒（默认 3，挥拍与步法节奏较快）")
    parser.add_argument("--max-frames", type=int, default=40, help="最多送入模型的帧数（默认 40）")
    parser.add_argument(
        "--json",
        metavar="FILE",
        nargs="?",
        const=True,
        help="把结果另存为 JSON；不带路径时存到视频同目录（<视频名>.report.json）",
    )
    args = parser.parse_args()

    report = analyze(args.video, args.backend, args.model, args.fps, args.max_frames)
    print_report(report)
    if args.json:
        json_path = Path(args.video).with_suffix(".report.json") if args.json is True else Path(args.json)
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        print(f"报告已保存：{json_path}")


if __name__ == "__main__":
    main()

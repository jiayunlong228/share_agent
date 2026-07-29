---
name: motion-analysis
description: 用多模态 AI 模型（默认 gpt-5.6）分析健身训练视频：识别动作类型（深蹲、俯卧撑等）、统计次数、评估动作质量并给出改进建议。当用户提供训练视频并想了解动作次数或动作质量时使用。
---

# 动作分析（AI 模型版）

## 何时使用

用户给出一个本地训练视频文件，希望得到：动作类型、完成次数、动作质量评估和改进建议。

## 前置条件

1. 依赖：`pip install openai opencv-python`（缺失时先安装）
2. 环境变量 `OPENAI_API_KEY` 必须已设置；未设置时提示用户配置，不要替用户编造密钥
3. 如用户使用自建/代理服务，设置 `OPENAI_BASE_URL`

## 使用方法

运行分析脚本（脚本与本文件同目录）：

```bash
python3 analyze.py <视频路径> --json report.json
```

可选参数：`--model`（默认 gpt-5.6，可换其他视觉模型）、`--fps`（抽帧频率，默认 2）、`--max-frames`（帧数上限，默认 30）。

## 输出解读

读取 stdout 摘要或 report.json，向用户解读：

- `exercise`：识别出的动作类型
- `reps` / `good_form_reps`：完成次数 / 动作标准的次数（抽帧推断，动作很快时建议调高 `--fps` 重跑）
- `form_issues` / `suggestions`：姿态问题与改进建议
- `summary`:一句话总结

## 注意事项

- 每次运行会调用付费模型 API；用户在意成本时说明默认约 30 帧、low detail，费用很低
- 建议用户侧面拍摄、全身入镜，识别更准

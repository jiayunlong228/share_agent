---
name: motion-analysis
description: 用多模态 AI 模型（默认 gpt-5.6）分析健身训练视频：识别动作类型（深蹲、俯卧撑等）、统计次数、评估动作质量并给出改进建议。当用户提供训练视频并想了解动作次数或动作质量时使用。
---

# 动作分析（AI 模型版）

## 何时使用

用户给出一个本地训练视频文件，希望得到：动作类型、完成次数、动作质量评估和改进建议。

## 前置条件

1. 基础依赖：`pip install opencv-python`（缺失时先安装）
2. 选择后端（按可用性自动选择，二者都问一下用户偏好也可以）：
   - **api**（默认）：需要 `pip install openai` 且已设置 `OPENAI_API_KEY`；未设置时提示用户配置，不要替用户编造密钥。自建/代理服务用 `OPENAI_BASE_URL`
   - **codex**：本地已安装并登录 Codex CLI（`codex login`，ChatGPT 账号），无需 API key。检测方式：`which codex`

## 使用方法

运行分析脚本（脚本与本文件同目录）：

```bash
python3 analyze.py <视频路径> --json report.json                 # api 后端
python3 analyze.py <视频路径> --backend codex --json report.json # codex 客户端后端
```

可选参数：`--model`（api 后端默认 gpt-5.6；codex 后端默认用客户端自身配置）、`--fps`（抽帧频率，默认 2）、`--max-frames`（帧数上限，默认 30）。

## 输出解读

读取 stdout 摘要或 report.json，向用户解读：

- `exercise`：识别出的动作类型
- `reps` / `good_form_reps`：完成次数 / 动作标准的次数（抽帧推断，动作很快时建议调高 `--fps` 重跑）
- `form_issues` / `suggestions`：姿态问题与改进建议
- `summary`:一句话总结

## 注意事项

- api 后端每次运行会调用付费 API（默认约 30 帧、low detail，费用很低）；codex 后端走 ChatGPT 订阅额度，无需 API key
- 建议用户侧面拍摄、全身入镜，识别更准

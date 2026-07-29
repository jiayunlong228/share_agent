---
name: tennis-analysis
description: 用多模态 AI 模型分析网球训练视频：识别正手/反手/发球/截击等击球类型并分类计数，评估引拍、击球点、随挥、步法等技术细节并给出改进建议。当用户提供网球视频并想了解击球统计或技术问题时使用。
---

# 网球动作分析

## 何时使用

用户给出一个本地网球训练/对拉/发球视频，希望得到：击球类型分类统计、技术细节评估（引拍、击球点、随挥、下肢发力与步法）和改进建议。

## 前置条件

1. 基础依赖：`pip install opencv-python`（缺失时先安装）
2. 选择后端（按可用性自动选择，二者都问一下用户偏好也可以）：
   - **codex**（默认）：本地已安装并登录 Codex CLI（`codex login`，ChatGPT 账号），无需 API key。检测方式：`which codex`
   - **api**：需要 `pip install openai` 且已设置 `OPENAI_API_KEY`；未设置时提示用户配置，不要替用户编造密钥。自建/代理服务用 `OPENAI_BASE_URL`

## 使用方法

运行分析脚本（脚本与本文件同目录）：

```bash
python3 analyze.py <视频路径> --json report.json               # codex 客户端后端（默认）
python3 analyze.py <视频路径> --backend api --json report.json # api 后端
```

可选参数：`--model`（api 后端默认 gpt-5.6；codex 后端默认用客户端自身配置）、`--fps`（抽帧频率，默认 3——挥拍较快）、`--max-frames`（帧数上限，默认 40）。

## 输出解读

读取 stdout 摘要或 report.json，向用户解读：

- `shots`：按击球类型分类的次数统计（正手抽球、反手抽球、发球、截击、高压球、切削等）
- `form_issues`：技术问题（引拍时机、击球点位置、随挥完整度、蹬转与重心、回位）
- `suggestions`：按优先级给出的改进建议
- `summary`：一句话总结

## 注意事项

- 帧是抽样的，次数为模型推断值；多拍对拉节奏快时建议调高 `--fps` 重跑
- api 后端每次运行会调用付费 API；codex 后端走 ChatGPT 订阅额度，无需 API key
- 建议用户从侧面或斜后方拍摄、全身与球拍入镜，识别更准

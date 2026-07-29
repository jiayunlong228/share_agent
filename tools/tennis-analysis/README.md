# tennis-analysis — 网球动作分析

拍一段网球训练视频，跑一条命令：从视频抽帧交给多模态 AI 模型，识别击球类型（正手、反手、发球、截击、高压、切削）并分类计数，评估引拍、击球点、随挥、下肢发力与步法，给出改进建议。

## 安装与配置

基础依赖：

```bash
pip install opencv-python
```

两种后端，任选其一：

**方式 A：Codex 客户端（默认）**——用本地已登录的 Codex CLI（ChatGPT 账号），不需要 API key：

```bash
npm install -g @openai/codex
codex login
```

**方式 B：API**——OpenAI 兼容接口，需要 API key：

```bash
pip install openai
export OPENAI_API_KEY=sk-...
# 可选：使用任意 OpenAI 兼容服务
# export OPENAI_BASE_URL=https://your-endpoint/v1
```

## 使用

```bash
python3 analyze.py rally.mp4                           # Codex 客户端后端（默认），无需 API key
python3 analyze.py rally.mp4 --backend api             # API 后端（gpt-5.6）
python3 analyze.py rally.mp4 --json                    # 报告存到视频同目录（<视频名>.report.json）
python3 analyze.py rally.mp4 --fps 4 --max-frames 50   # 节奏快的对拉可调高抽帧
```

输出示例：

```
视频：rally.mp4（45.2 秒，抽 40 帧，codex/codex 默认模型）
击球统计（共 18 次）：
  正手抽球：11 次
  反手抽球：6 次
  截击：1 次
问题：正手击球点偏晚，多次在身体侧后方触球
问题：随挥不完整，击球后手臂过早收住
建议：迎球时提前完成转体引拍，在身体前侧约一个球拍距离处触球
总结：正反手衔接流畅，重点改进击球点位置
```

## 参数

| 参数 | 默认 | 说明 |
|------|------|------|
| `--backend` | `codex` | `codex` = 本地 Codex CLI 客户端；`api` = OpenAI 兼容接口 |
| `--model` | api 后端 `gpt-5.6`；codex 后端用客户端自身配置 | 多模态模型名 |
| `--fps` | 3 | 抽帧频率（帧/秒），挥拍快、对拉密集时调高 |
| `--max-frames` | 40 | 送入模型的帧数上限，控制成本 |

## 拍摄建议

- 侧面或斜后方拍摄，全身和球拍完整入镜
- 尽量让击球瞬间清晰（光线充足、快门优先）

## 已知限制 / 后续方向

- 帧是抽样的，次数为模型推断值
- api 后端每次分析会产生调用费用；codex 后端走 ChatGPT 订阅额度
- 计划：发球专项模式（抛球高度、击球点、膝部弯曲的逐项打分）

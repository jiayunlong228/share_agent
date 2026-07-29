# badminton-analysis — 羽毛球动作分析

拍一段羽毛球训练视频，跑一条命令：从视频抽帧交给多模态 AI 模型，识别击球类型（高远球、杀球、吊球、平抽挡、挑球、网前搓放、发球）并分类计数，评估握拍发力、架拍转体、击球点高度与步法回中，给出改进建议。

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
python3 analyze.py training.mp4                           # Codex 客户端后端（默认），无需 API key
python3 analyze.py training.mp4 --backend api             # API 后端（gpt-5.6）
python3 analyze.py training.mp4 --json                    # 报告存到视频同目录（<视频名>.report.json）
python3 analyze.py training.mp4 --fps 4 --max-frames 50   # 平抽挡等快节奏可调高抽帧
```

输出示例：

```
视频：training.mp4（38.6 秒，抽 40 帧，codex/codex 默认模型）
击球统计（共 22 次）：
  高远球：9 次
  杀球：5 次
  吊球：3 次
  网前搓放：5 次
问题：后场击球架拍偏晚，多次被动在肩部以下触球
问题：杀球后重心停留在后场，回中不及时
建议：对方回后场球时第一时间侧身架拍，争取在最高点击球
总结：网前手感不错，重点改进后场架拍时机和回中意识
```

## 参数

| 参数 | 默认 | 说明 |
|------|------|------|
| `--backend` | `codex` | `codex` = 本地 Codex CLI 客户端；`api` = OpenAI 兼容接口 |
| `--model` | api 后端 `gpt-5.6`；codex 后端用客户端自身配置 | 多模态模型名 |
| `--fps` | 3 | 抽帧频率（帧/秒），平抽挡等快节奏时调高 |
| `--max-frames` | 40 | 送入模型的帧数上限，控制成本 |

## 拍摄建议

- 场地侧后方拍摄，全身和球拍完整入镜
- 光线充足，尽量让挥拍瞬间清晰

## 已知限制 / 后续方向

- 帧是抽样的，次数为模型推断值
- api 后端每次分析会产生调用费用；codex 后端走 ChatGPT 订阅额度
- 计划：步法专项模式（米字步到位率、回中速度的逐项分析）

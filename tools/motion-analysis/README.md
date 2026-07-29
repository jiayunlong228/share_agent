# motion-analysis — 视频动作分析（AI 模型版）

对着手机拍一段训练视频，跑一条命令：从视频抽帧交给多模态 AI 模型（默认 **gpt-5.6**），由模型识别动作类型、统计次数并给出质量反馈。不写死动作规则，深蹲、俯卧撑等都能识别。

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
python3 analyze.py workout.mp4                           # Codex 客户端后端（默认），无需 API key
python3 analyze.py workout.mp4 --backend api             # API 后端（gpt-5.6）
python3 analyze.py workout.mp4 --json report.json        # 另存 JSON 报告
python3 analyze.py workout.mp4 --fps 2 --max-frames 30   # 调整抽帧频率 / 帧数上限
```

输出示例：

```
视频：workout.mp4（32.5 秒，抽 30 帧，模型 gpt-5.6）
动作类型：深蹲
完成次数：12，其中动作标准：9 次
问题：部分动作下蹲深度不足，大腿未到水平位置
建议：下蹲时臀部继续下沉至大腿与地面平行
总结：整体节奏稳定，深度还有提升空间
```

## 参数

| 参数 | 默认 | 说明 |
|------|------|------|
| `--backend` | `codex` | `codex` = 本地 Codex CLI 客户端；`api` = OpenAI 兼容接口 |
| `--model` | api 后端 `gpt-5.6`；codex 后端用客户端自身配置 | 多模态模型名 |
| `--fps` | 2 | 抽帧频率（帧/秒），动作快时可调高 |
| `--max-frames` | 30 | 送入模型的帧数上限，控制成本 |

## 拍摄建议

- 侧面拍摄、全身入镜，模型更容易判断深度和姿态
- 光线充足、背景简单

## 已知限制 / 后续方向

- 帧是抽样的，次数为模型推断值；动作很快时建议调高 `--fps`
- api 后端每次分析会产生调用费用（默认 30 帧、low detail，成本很低）；codex 后端走 ChatGPT 订阅额度
- 计划：支持直接传视频的模型接口、摄像头实时模式

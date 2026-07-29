# motion-analysis — 视频动作分析（AI 模型版）

对着手机拍一段训练视频，跑一条命令：从视频抽帧交给多模态 AI 模型（默认 **gpt-5.6**），由模型识别动作类型、统计次数并给出质量反馈。不写死动作规则，深蹲、俯卧撑等都能识别。

## 安装与配置

```bash
pip install openai opencv-python
export OPENAI_API_KEY=sk-...
# 可选：使用任意 OpenAI 兼容服务
# export OPENAI_BASE_URL=https://your-endpoint/v1
```

## 使用

```bash
python3 analyze.py workout.mp4
python3 analyze.py workout.mp4 --json report.json        # 另存 JSON 报告
python3 analyze.py workout.mp4 --model gpt-5.6 --fps 2   # 指定模型 / 抽帧频率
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
| `--model` | `gpt-5.6` | 多模态模型名，可换成任何 OpenAI 兼容的视觉模型 |
| `--fps` | 2 | 抽帧频率（帧/秒），动作快时可调高 |
| `--max-frames` | 30 | 送入模型的帧数上限，控制成本 |

## 拍摄建议

- 侧面拍摄、全身入镜，模型更容易判断深度和姿态
- 光线充足、背景简单

## 已知限制 / 后续方向

- 帧是抽样的，次数为模型推断值；动作很快时建议调高 `--fps`
- 每次分析会产生模型调用费用（默认 30 帧、low detail，成本很低）
- 计划：支持直接传视频的模型接口、摄像头实时模式

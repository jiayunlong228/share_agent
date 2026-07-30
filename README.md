# Share Agent — AI 生活 Skill 共建平台

一个 **UGC 共建** 的开源平台：大家把自己做的 AI 生活小工具打包成 **Agent Skill**（`SKILL.md` + 脚本）分享到这里，其他人一条命令装进自己的 AI Agent（Claude Code、Codex 等）就能用。

**仓库本身就是平台**：

- 每个工具都是一个 Skill：`SKILL.md` 告诉 Agent 何时用、怎么用，脚本负责干活——纯文件形态，天然适配各种支持 Skills 的 AI Agent
- 贡献者把 Skill 登记进 [`registry/tools.json`](registry/tools.json)（代码放本仓库 `tools/`，或登记自己的 GitHub 仓库）
- 使用者通过 `share` CLI 浏览、拉取、安装
- 平台鼓励互相支持：一条命令给所有贡献者的仓库点 star ⭐

## 快速开始

```bash
git clone https://github.com/jiayunlong228/share_agent.git
cd share_agent

# 浏览所有 Skill
python3 cli/share.py list

# 安装到你的 AI Agent（默认装到 ~/.claude/skills/）
python3 cli/share.py install tennis-analysis
python3 cli/share.py install tennis-analysis --agent codex   # 装到 ~/.codex/skills/
python3 cli/share.py install tennis-analysis --to /some/dir  # 自定义目录

# 只拉取不安装（外部工具 clone 到 workspace/）
python3 cli/share.py pull <tool>

# 给所有贡献者的仓库点 star（需要安装并登录 gh CLI）
python3 cli/share.py star --all
```

装好后，直接在 Agent 里说「帮我分析这段网球视频」，Agent 会自动调用对应 Skill。

## 内置 Skill

| Skill | 说明 |
|-------|------|
| [tennis-analysis](tools/tennis-analysis/) | 网球动作分析：识别正手/反手/发球等击球类型并分类计数，评估引拍、击球点、随挥与步法 |
| [badminton-analysis](tools/badminton-analysis/) | 羽毛球动作分析：识别高远球/杀球/吊球等击球类型并分类计数，评估握拍发力、架拍转体与步法回中 |
| [golf-analysis](tools/golf-analysis/) | 高尔夫动作分析：识别全挥杆/劈起/切杆/推杆等挥杆类型并分类计数，评估站位、上杆转体、下杆节奏、击球姿态与收杆平衡 |

## 参与共建

**不会写代码？提需求也是贡献。** 开一个 [🙋 求工具 Issue](../../issues/new?template=tool-request.yml)：描述你的生活场景、给一个参考 App 和它的功能点，社区来实现同类功能。需求被实现后，工具说明里会记上你作为需求提出者。

想动手做，看 [CONTRIBUTING.md](CONTRIBUTING.md)——两种方式：

1. **内置 Skill**：把 `SKILL.md` + 脚本放进 `tools/<你的工具名>/`，登记进注册表
2. **外部仓库**：Skill 放在你自己的 GitHub 仓库里，只需要在注册表里登记一条记录

也可以到 [tool-request 需求池](../../issues?q=is%3Aissue+is%3Aopen+label%3Atool-request) 认领一个大家想要的工具来实现。

## 愿景

- 用 AI 辅助生活的小工具越来越多，但散落各处；这里做一个统一入口，共建共享
- Skill（markdown + 脚本）是目前最通用的 Agent 能力分发形态，不绑定任何单一 Agent
- 先以 GitHub 开源仓库为载体跑通模式，未来再考虑云端托管 / App 化

## License

[MIT](LICENSE)

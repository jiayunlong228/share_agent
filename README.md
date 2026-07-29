# Share Agent — AI 生活工具共建平台

一个 **UGC 共建** 的开源平台：大家把自己做的 AI 生活小工具（Agent、脚本、组件）分享到这里，其他人一条命令拉下来就能用。

**仓库本身就是平台**：

- 贡献者把工具登记进 [`registry/tools.json`](registry/tools.json)（内置组件直接放进 `tools/`，外部工具登记自己的 GitHub 仓库地址即可）
- 使用者通过 `share` CLI 浏览、拉取工具
- 平台鼓励互相支持：一条命令给所有贡献者的仓库点 star ⭐

## 快速开始

```bash
git clone https://github.com/<org>/share_agent.git
cd share_agent

# 浏览所有工具
python3 cli/share.py list

# 拉取某个工具（外部工具会 clone 到 workspace/ 目录）
python3 cli/share.py pull motion-analysis

# 给所有贡献者的仓库点 star（需要安装并登录 gh CLI）
python3 cli/share.py star --all
```

### 国内网络加速

拉取外部仓库时可以加镜像前缀：

```bash
python3 cli/share.py pull <tool> --mirror https://ghproxy.com/
```

也可以写进 `~/.share_agent.json`：

```json
{ "mirror": "https://ghproxy.com/" }
```

## 内置组件

| 工具 | 说明 |
|------|------|
| [motion-analysis](tools/motion-analysis/) | 视频动作分析：姿态关键点、深蹲计数与关节角度反馈，服务日常健身 |

## 参与共建

看 [CONTRIBUTING.md](CONTRIBUTING.md)——两种方式：

1. **内置组件**：把工具代码放进 `tools/<你的工具名>/`，附上 README，登记进注册表
2. **外部仓库**：工具放在你自己的 GitHub 仓库里，只需要在注册表里登记一条记录

## 愿景

- 用 AI 辅助生活的小工具越来越多，但散落各处；这里做一个统一入口，共建共享
- 先以 GitHub 开源仓库为载体跑通模式，未来再考虑云端托管 / 国内镜像分发 / App 化

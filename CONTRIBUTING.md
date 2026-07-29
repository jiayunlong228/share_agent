# 参与共建

欢迎分享你做的 AI 生活工具！两种贡献方式，选一种即可。

## 方式一：内置组件（代码放本仓库）

1. Fork 本仓库
2. 在 `tools/<你的工具名>/` 下放入代码，必须包含：
   - `README.md`：工具做什么、怎么装依赖、怎么运行
   - 可直接运行的入口（脚本或命令）
3. 在 `registry/tools.json` 追加一条记录（见下方格式）
4. 提 Pull Request

## 方式二：外部仓库（代码放你自己的 GitHub 仓库）

工具留在你自己的仓库里，只需在 `registry/tools.json` 登记一条记录并提 PR。
使用者会通过 `share pull` 把你的仓库 clone 下来，也可以通过 `share star` 给你的仓库点 star。

## 注册表格式

`registry/tools.json` 中每条记录：

```json
{
  "name": "my-cool-tool",
  "type": "external",
  "repo": "https://github.com/yourname/my-cool-tool",
  "author": "yourname",
  "description": "一句话说明这个工具解决什么生活问题",
  "tags": ["health", "cli"]
}
```

字段说明：

| 字段 | 必填 | 说明 |
|------|------|------|
| `name` | 是 | 唯一名称，小写字母 + 连字符 |
| `type` | 是 | `builtin`（代码在本仓库 `tools/` 下）或 `external`（自己的仓库） |
| `path` | builtin 必填 | 本仓库内路径，如 `tools/motion-analysis` |
| `repo` | external 必填 | GitHub 仓库地址（https） |
| `author` | 是 | GitHub 用户名 |
| `description` | 是 | 一句话描述 |
| `tags` | 否 | 分类标签 |

## 收录标准

- 服务真实的生活场景（健康、饮食、出行、家庭、学习……）
- 有清晰的 README，别人拉下来能跑起来
- 开源许可（建议 MIT / Apache-2.0）
- 不含恶意代码、不采集用户隐私数据

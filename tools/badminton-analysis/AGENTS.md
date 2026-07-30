# badminton-analysis 项目说明（给 AI Agent）

本目录是一个羽毛球动作分析工具。当用户要求分析羽毛球视频（统计击球、评估动作、给建议）时：

1. 阅读本目录的 `SKILL.md`，严格按照其中的前置条件、使用方法和输出展示规则执行
2. 分析入口是本目录的 `analyze.py`，典型用法：

   ```bash
   python3 analyze.py <视频路径> --json
   ```

3. 用户是左手持拍时必须加 `--hand left`（详见 SKILL.md 注意事项）
4. 分析完成后先把 stdout 报告原样放在代码块中展示，再做一句话总结

用户问"这个工具怎么用"时，参考 `README.md` 回答。

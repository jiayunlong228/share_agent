---
name: badminton-analysis
description: 用多模态 AI 模型分析羽毛球训练视频：识别高远球/杀球/吊球/网前搓放等击球类型并分类计数，评估握拍发力、架拍转体、击球点高度、步法回中等技术细节并给出改进建议。当用户提供羽毛球视频并想了解击球统计或技术问题时使用。
---

# 羽毛球动作分析

## 何时使用

用户给出一个本地羽毛球训练/多球/对打视频，希望得到：击球类型分类统计、技术细节评估（握拍发力、架拍侧身、击球点、步法）和改进建议。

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

可选参数：`--hand left|right`（球员持拍手，**已知用户是左手/右手持拍时务必传入**，模型自行判断时存在右手默认偏见）、`--model`（api 后端默认 gpt-5.6；codex 后端默认用客户端自身配置）、`--fps`（抽帧频率，默认 3——挥拍与步法较快）、`--max-frames`（帧数上限，默认 40）。

## 输出展示

分析完成后，**先把脚本 stdout 打印的完整报告原样放在代码块（等宽格式）中展示给用户**——报告中的评分条、分隔线依赖等宽字体对齐，不要改写、截断或重新排版。然后再用一两句话点出最重要的结论，并邀请用户追问。

用户追问时，基于 report.json 的字段展开解读：

- `shots`：按击球类型分类的次数统计与质量点评（count 为 0 的类型可忽略）
- `scores`：五个技术维度评分（1-10）：grip_power 握拍发力、preparation 架拍准备、body_rotation 转体侧身、contact_point 击球点、footwork 步法回中
- `overall_score` / `level_estimate`：综合评分与水平估计
- `strengths` / `form_issues`：亮点与技术问题
- `key_moments`：带时间戳的关键时刻，可引导用户拖动进度条对照回看
- `suggestions`：按优先级排序的改进建议
- `drills`：训练处方（练习名、做法、练习量），适合用户问"我该怎么练"时展开
- `summary`：一句话总结

## 注意事项

- 分析前如果用户提到过自己的持拍手（如“我是左撇子”），必须传 `--hand`；报告中的左右方位描述（击球点、发力侧）都依赖这个信息，弄反会给出有害的建议
- 帧是抽样的，次数为模型推断值；平抽挡等快节奏多拍建议调高 `--fps` 重跑
- api 后端每次运行会调用付费 API；codex 后端走 ChatGPT 订阅额度，无需 API key
- 建议用户从场地侧后方拍摄、全身与球拍入镜，识别更准

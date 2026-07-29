# motion-analysis — 视频动作分析

对着手机拍一段深蹲视频，跑一条命令，得到次数统计和动作质量反馈。基于 [MediaPipe Pose](https://developers.google.com/mediapipe) 的姿态关键点。

## 安装

```bash
pip install mediapipe opencv-python
```

## 使用

```bash
python3 analyze.py workout.mp4
python3 analyze.py workout.mp4 --json report.json   # 另存 JSON 报告
```

输出示例：

```
视频：workout.mp4（32.5 秒）
深蹲次数：12，其中蹲到标准深度（膝角 ≤ 90°）：9 次
每次最低膝角：[85.2, 92.1, ...]
平均躯干-大腿夹角：52.3°
提示：部分动作深度不足，试着蹲到大腿与地面平行
```

## 拍摄建议

- 侧面拍摄，全身入镜（分析用的是右侧髋、膝、踝关键点）
- 光线充足、背景简单，识别更稳定

## 已知限制 / 后续方向

- 目前只支持深蹲；俯卧撑、开合跳等动作模板欢迎 PR
- 只用右侧关键点，被遮挡时准确率下降
- 计划支持摄像头实时模式

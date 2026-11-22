# AirPen · 隔空书写

一个本地桌面交互原型。用摄像头追踪手部关键点，将动作转换为画线、悬停和清空，不需要触屏或手写板。

## 体验流程

| 动作 | 反馈 |
| --- | --- |
| 伸出食指指向画面 | 跟随指尖位置画线 |
| 张开手掌 | 停止落笔，可移动到下一笔起点 |
| 握拳达到 5 个识别帧 | 清空画布 |

窗口中显示当前手势状态。按 `1`–`5` 或点击色块换颜色，按 `+` / `-` 改笔粗，按 `C` 清空，按 `Esc` 退出。

## 两个交互取舍

- 对指尖位置做指数移动平均，让笔迹更平滑，但对突然变向的响应会稍慢。[笔迹代码](drawing_engine.py)
- 清空需要多帧手势确认，短暂的握拳先当作悬停来处理。[手势规则](gesture_recognizer.py)

## 本地运行

根据 [入口代码](main.py) 和 [依赖清单](requirements.txt) 整理。需要 Python、可用摄像头以及能打开 OpenCV 窗口的桌面环境。

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Windows PowerShell 用户可用 `& .\.venv\Scripts\Activate.ps1` 激活环境。

目前没有在线演示，摄像头运行未在此验证。程序只处理单手，默认使用系统的第一个摄像头；手势识别会受光照和遮挡影响。跟踪使用 [MediaPipe](hand_tracker.py)，所用版本需提供 `mp.solutions.hands`；依赖清单尚未固定已验证的版本组合。

# 露娜·终焉「涂鸦法则」

[![露娜·终焉「涂鸦法则」同人 PV 封面](output/Cover.png)](https://github.com/tangzihao1990/Luna-Graffiti-PV/releases/tag/v1.0.0)

《战双帕弥什》非官方同人动态漫画短片。露娜戴上耳机，穿过霓虹高架，再用喷漆把镜头涂成一枚旋转的月轮。

**25.6 秒 · 1920 × 1080 · 30 帧/秒 · 立体声**

## 观看和素材

- [高码率成片（100 MB）](https://github.com/tangzihao1990/Luna-Graffiti-PV/releases/download/v1.0.0/Luna_Graffiti_Code.mp4) 和 [分享版（24 MB）](https://github.com/tangzihao1990/Luna-Graffiti-PV/releases/download/v1.0.0/Luna_Graffiti_Code_Share.mp4) 均为 1080p。分享版单独渲染并限制峰值码率。
- [封面](output/Cover.png) 取自 23.6 秒处。
- [Orbital Ink（WAV）](https://github.com/tangzihao1990/Luna-Graffiti-PV/releases/download/v1.0.0/Orbital_Ink.wav) 是本片的电子配乐与拟音混音，150 BPM。喷雾、摇珠、耳机按键、轮滑和风声均由程序合成。
- [分镜素材](assets/) 按用户提供的游戏结算截图再创作，使用内置 ImageGen 生成，不含游戏界面。涂装名称与街头喷漆主题参考[战双帕弥什涂装介绍](https://www.taptap.cn/moment/734735348331971288)。网络图片未剪入成片。人物及涂装属于原作，生成分镜中的服装、手部和机械结构存在细节差异。
- [生成提示词](prompts.md) 列出了每个文件的输入参考及最终提示词。

## 分镜时间

| 时间（秒） | 内容 |
| --- | --- |
| 0–3.2 | 高架桥夜景，耳机接通，帽檐下睁眼 |
| 3.2–6.4 | 喷罐与轮靴特写，起步 |
| 6.4–12.8 | 轮滑循环、横移追拍与正反打 |
| 12.8–16 | 喷漆覆盖画面，笑脸切换到月轮 |
| 16–19.2 | 跃起，月轮环绕，剪影收束 |
| 19.2–22.4 | 悬空定格与涂鸦轨迹 |
| 22.4–25.6 | 涂装标题，眨眼，收尾 |

## 重新渲染

源码包包含渲染代码、全部分镜和提示词。成片与音频由以下命令生成。测试环境为 Windows、Python 3.12、OpenGL 3.3，排版使用微软雅黑、Bahnschrift、Impact、Consolas。合成过程不需再次调用图像生成工具。

```powershell
python -m pip install --target .deps -r requirements.txt
python score.py
python motion.py
python motion.py --share
```

`cuts.py` 按拍编排镜头，每拍 12 帧。`motion.py` 负责镜头、文字、粒子与编码。`comp.glsl` 负责城市视差、轮滑路面、喷漆和月轮光迹。`finish.glsl` 负责光晕、运动模糊和调色。使用 `python motion.py --draft` 可快速输出 960 × 540 预览。

工作目录内的 output 与 work 会由脚本自动建立。同名渲染结果将被覆盖。

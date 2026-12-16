# 露娜·终焉「涂鸦法则」

[![露娜·终焉「涂鸦法则」同人 PV 封面](output/Cover.png)](https://github.com/tangzihao1990/Luna-Graffiti-PV/releases/tag/v1.1.0)

《战双帕弥什》非官方同人动态漫画短片。露娜戴上耳机，在高架桥下挥手召回月轮。红色核心被交叉的光轨击碎，喷漆将镜头涂成笑脸。

**25.6 秒 · 1920 × 1080 · 30 帧/秒 · 立体声**

## 月轮战斗版 v1.1.0

这一版重剪了第 4.6 至 12.8 秒。轮靴仍是涂装的一部分，起步和横向滑行镜头改为悬空出招、月轮折返与交叉合击。音乐保留原曲《Orbital Ink》，去掉了轮滑声，保留了蓄力声与月轮飞过的风声。五次命中均已去掉打击声和余音，配乐也不会在命中时被压低。新增分镜和参考见[战斗段提示词](battle-prompts.md)。

- [1080p 分享版（24 MB）](https://github.com/tangzihao1990/Luna-Graffiti-PV/releases/download/v1.1.0/Luna_Graffiti_Code_Battle_NoHits_Share.mp4)
- [高码率完整版（103 MB）](https://github.com/tangzihao1990/Luna-Graffiti-PV/releases/download/v1.1.0/Luna_Graffiti_Code_Battle_NoHits.mp4)
- [战斗片段（8.2 秒）](https://github.com/tangzihao1990/Luna-Graffiti-PV/releases/download/v1.1.0/Luna_Battle_NoHits_Cut.mp4)
- [源码包](https://github.com/tangzihao1990/Luna-Graffiti-PV/releases/download/v1.1.0/Luna_Battle_NoHits_Source.zip)

默认渲染会在 `output/` 中生成两种码率的完整版，以及立体声混音 `Orbital_Ink_Battle_NoHits.wav`。

## 衍生视觉设计 · 终焉月蚀

[![终焉月蚀主标志与 LUNA 字标](design/eclipse/eclipse-cover.webp)](design/eclipse/)

以断开的月环和四芒星构成主标志，用深空黑、月白和少量猩红延续露娜·终焉的月轮意象。由我提出设计需求并选定黑红版本，Codex 6.3 Astra 在 Figma 中搭建标志组件与视觉规范。

[查看完整视觉规范与应用示例](design/eclipse/)

## 初版 v1.0.0 和共用素材

- [高码率成片（100 MB）](https://github.com/tangzihao1990/Luna-Graffiti-PV/releases/download/v1.0.0/Luna_Graffiti_Code.mp4) 和 [分享版（24 MB）](https://github.com/tangzihao1990/Luna-Graffiti-PV/releases/download/v1.0.0/Luna_Graffiti_Code_Share.mp4) 均为 1080p。分享版单独渲染并限制峰值码率。
- [封面](output/Cover.png) 取自 23.6 秒处。
- [Orbital Ink（WAV）](https://github.com/tangzihao1990/Luna-Graffiti-PV/releases/download/v1.0.0/Orbital_Ink.wav) 是本片的电子配乐与拟音混音，150 BPM。喷雾、摇珠、耳机按键、轮滑和风声均由程序合成。
- [分镜素材](assets/) 按用户提供的游戏结算截图再创作，使用内置 ImageGen 生成，不含游戏界面。涂装名称与街头喷漆主题参考[战双帕弥什涂装介绍](https://www.taptap.cn/moment/734735348331971288)。网络图片未剪入成片。人物及涂装属于原作，生成分镜中的服装、手部和机械结构存在细节差异。
- [生成提示词](prompts.md) 列出了每个文件的输入参考及最终提示词。

## 战斗版分镜时间

| 时间（秒） | 内容 |
| --- | --- |
| 0–4.6 | 高架桥夜景，耳机接通，帽檐下睁眼，喷罐特写 |
| 4.6–6.4 | 指尖亮起，浮游机械逼近 |
| 6.4–8 | 露娜悬空挥臂，青色与荧光黄月轮依次击中目标 |
| 8–9.6 | 挥手召回，反向追拍月轮折返 |
| 9.6–12.8 | 双臂交叉蓄力，张臂释放，双轮合击，红瞳特写 |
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

`cuts.py` 按拍编排原版镜头，每拍 12 帧。`battle.py` 替换第 138 至 383 帧，负责角色动作、月轮轨迹和机械碎片。`motion.py` 负责镜头、文字、粒子与编码。`comp.glsl` 负责城市视差、轮滑路面、喷漆和月轮光迹。`finish.glsl` 负责光晕、运动模糊和调色。使用 `python motion.py --draft` 可快速输出 960 × 540 预览。

要单独重建原版，请依次运行 `python score.py --original` 和 `python motion.py --original`。加上 `--share` 可以渲染原版分享文件。

工作目录内的 output 与 work 会由脚本自动建立。同名渲染结果将被覆盖。

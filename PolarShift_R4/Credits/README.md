# 角色、音效和语音署名

## 人物

原作 [Spacesuit (Confederation of Planets)](https://sketchfab.com/3d-models/spacesuit-confederation-of-planets-da7b5c14bc634f8283e2d21343afa7cc)，作者 [tnnv](https://sketchfab.com/tnnv)，原文件标明 [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/)。保留作者署名和链接。该署名不代表作者为本项目背书。

本次沿用团队本机 SH-01 的橙白服装、骨架和近眼手臂。已移除面屏内独立头部，调整手腕层级、胶垫、织物和外观，编排 61 段源动作，加入深色不透光面屏、外置通信模块、胸挂、机动背包和暗色敌对材质。舱外玩家与地面玩家共用一个人物设计。

## 运动参考和制作

使用 [Carnegie Mellon University Graphics Lab 动作数据库](https://mocap.cs.cmu.edu/) 的行走及跑步样本（35_01、35_17、16_45）提取节奏、髋肩和足尖曲线，按本项目骨长、负重动作和厚靴接触几何重新求解。下蹲、持物、转向、跳跃与失重姿态按角色重做。未在交付包中附带原始 C3D 和中间分析表。请保留以下致谢。另行分发动作数据前请查阅上游使用条件。

> The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.

- 冰原山脊补用 [Poly Haven · Rock Face 03](https://polyhaven.com/a/rock_face_03) 的 2K 遮蔽、位移、DirectX 法线及粗糙度图，Dario Barresi 与 Rico Cilliers，见 [CC0 说明](https://polyhaven.com/license)。项目中做了地形采样与冰雪表面适配。

## 音效和语音

- 原创配乐使用 [Versilian Studios Chamber Orchestra 2 Community Edition](https://versilian-studios.com/vsco-community/) 乐器采样。[样本仓库快照](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e) 中选用 37 个 CC0 采样。索引见 `Instruments.json`。
- 部分金属脚步取自 GiocoSound 的 [Metal Footsteps](https://freesound.org/people/GiocoSound/packs/23825/) 素材，包括 [421132](https://freesound.org/people/GiocoSound/sounds/421132/)、[421133](https://freesound.org/people/GiocoSound/sounds/421133/)、[421134](https://freesound.org/people/GiocoSound/sounds/421134/)、[421136](https://freesound.org/people/GiocoSound/sounds/421136/) 和 [421137](https://freesound.org/people/GiocoSound/sounds/421137/)。[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)。分切、均衡及空间化后使用，见 `Footsteps.json`。
- 中文电台与独白为本项目编写。通过 [sherpa-onnx](https://k2-fsa.github.io/sherpa/onnx/tts/all/Chinese-English/kokoro-multi-lang-v1_1.html) 和 [Kokoro 82M v1.1-zh](https://huggingface.co/hexgrad/Kokoro-82M-v1.1-zh) 在本机合成，经电台滤波、压缩及空间混音。未附语音模型。

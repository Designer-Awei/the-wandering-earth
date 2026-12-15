# The Wandering Earth · 流浪地球：远征（暂名）

**如果《流浪地球》做成 3A 游戏，会是什么样？** 三人使用 Agent、Unreal Engine 和 Blender 制作的非官方科幻游戏演示。已有四个独立网页小样；下一轮试行一个主 Agent 带子代理做从冰原到轨道、返地并亲手启动行星发动机的可玩样板，不以录出片头作为可玩验收。

**[玩法试验台](Docs/Design/Playtest.html)**　拉取后双击 `Docs/Design/Playtest.html`，按 1–4 任选场景。用 A / D、空格操作，R 重试。详见 [玩法设计](Docs/Design/GDD.md)。

[资产预览](preview/README.md) · [协作规则](AGENTS.md) · [分工与排期](Docs/Production/Plan.md) · [资产表](Docs/Assets/Register.csv) · [场景参考图](reference/README.md) · [分镜](Docs/Storyboards/Opening.md)

**本轮开工入口：** [3A 制作核心模板](Docs/Production/CorePrompt.md) · [主 Agent 自主迭代](Docs/Production/AgentPilot.md) · [试运行资产目录](Docs/Assets/PilotAssets.csv)。先看 B 站对标，再做灰盒、独立试玩、修复、回归，最后只交一个可运行版本。

**连贯版搭建入口：** [五阶段玩法](Docs/Design/PlayDirection.md) · [灰盒地图与转场](Docs/Design/MapFlow.md) · [核心场景与资产](Docs/Assets/CoreSceneAssets.md)。这些是下一版设计；上面的网页仍是独立小样，片头另有分镜。

## 仓库操作与旧小样资产交付

**三岗统一在 `main` 上协作，直接推送，不另建开发分支或 PR。** 开工前在干净的 `main` 上执行 `git pull --ff-only origin main`。完成检查并提交后执行 `git push origin main`。若队友先推送了更新，按 [协作规则](AGENTS.md) 同步后再推，禁止强推。

1. 安装 Git LFS，执行 `git lfs install`、`git clone https://github.com/Designer-Awei/the-wandering-earth.git`，进入仓库后执行 `git lfs pull`。已有工作区先看 `git status -sb`。
2. 先读 [AGENTS.md](AGENTS.md)。连贯版由主 Agent 在独立工作区分派并集成；仅维护旧样片时沿用[原任务认领表](Docs/Production/Plan.md)。首轮先对齐尺度、骨架和可交互件。
3. **先核对并复用唯一 UE 工程**，确认 UE 版本与插件；没有工程时由主 Agent 协调创建唯一的 `Unreal/TWE.uproject`，不各自开一套。先验证接口，再分头做内容。具体工具版本见 [版本记录](Docs/Production/Versions.md)。
4. 从根目录执行 `python Tools/check.py` 校验表格和文档。打开 [参考图目录](reference/README.md) 或双击 `reference/index.html` 对照工作。在线图由原站提供。
5. 对外推送实际资产时，同批把对应的 **5 秒 MP4** 放到根目录 [preview/](preview/README.md)。人物岗另交四场景各自的静态正视图、侧视图和动作演示。按场景打开文件即可查看。

| 章节 | 需要录到的瞬间 | 关卡任务 | 图板 |
|---|---|---|---|
| 01 冰原远征 | 全轮同向，车身横移穿过偏置窄闸 | [驾驶](Docs/Levels/01-Ice.md) | [冰原](reference/01-Ice/README.md) |
| 02 天梯危机 | 借失重松手，横穿舷窗截停巡检机 | [升空](Docs/Levels/02-Lift.md) | [天梯](reference/02-Lift/README.md) |
| 03 地球之外 | 反推停稳，拍下地球和木星的合影 | [失重](Docs/Levels/03-Orbit.md) | [轨道](reference/03-Orbit/README.md) |
| 04 行星之心 | 提前松杆，余推让最后一场日落停住 | [启动](Docs/Levels/04-Core.md) | [地心](reference/04-Core/README.md) |

## 制作手册

- [GDD · 玩法和范围](Docs/Design/GDD.md) · [TDD · 系统与接口](Docs/Technical/TDD.md) · [美术指导](Docs/ArtDirection/Guide.md)
- [Blender → UE 交付](Docs/Technical/Pipeline.md) · [资产编号和状态](Docs/Assets/README.md) · [联调与验收](Docs/Production/Review.md)
- [UE 目录](Unreal/README.md) · [Blender 目录](Blender/README.md) · [交接模板](Docs/Production/Handoff.md)

公开仓库仅收录可以公开的项目文件。电影、游戏、商标与参考图归各自权利方所有。未附第三方素材再分发授权。原创演绎、实机录制、引擎过场与离线 CG 需分别标注。

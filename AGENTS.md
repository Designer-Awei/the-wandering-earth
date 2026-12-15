# 项目协作规则

适用于本仓库所有人及 Agent。以中文更新文档，代码、目录与资产标识使用 ASCII。开始前再读工作路径内层的 AGENTS.md。

## 当前试运行｜主 Agent 带队

- 先读[3A 制作核心模板](Docs/Production/CorePrompt.md)与[自主迭代试运行](Docs/Production/AgentPilot.md)和[本轮资产目录](Docs/Assets/PilotAssets.csv)。主 Agent 统筹 B 站实机对标、子代理实现、独立试玩、修复与复测，最终只交一个可运行版本供人验收。GAME／CHAR／ENV 仍标资产和文件归属，不作为试运行的逐岗人工签收。
- 试运行先在独立工作区完成冰原到轨道、再返地并由玩家亲手启动行星发动机的完整链。旧玩法和转场设计是待验证的假设，主 Agent 可根据试玩推翻，记录替代方案并复测连通和原著细节。日常可逆决策由主 Agent 做；许可不清、覆盖别人改动或不可逆发布才暂停。试运行的内部候选不要求逐件视频，不得冒充公开交付。公开提交与旧样片仍遵守下方规则。

## 连贯版入口

- [五阶段玩法方向](Docs/Design/PlayDirection.md) · [灰盒地图、房间与转场](Docs/Design/MapFlow.md) · [核心场景与资产分工](Docs/Assets/CoreSceneAssets.md)。新连贯版按这三处交接；[四关独立小样](Docs/Design/GDD.md)与[独立片头](Docs/Storyboards/Opening.md)各自保留，不作为连贯版已完成的证明。

## 每次接手

1. 连贯版试运行先读上述入口和场景接口；维护四关独立小样时读 README、旧排期、对应关卡、Docs/Assets/Register.csv 和 reference 对应图板。确认岗位、资产 ID、依赖、镜头、验收条件。没有指定岗位时先从任务路径与已认领记录判断，有重叠才协调。
2. 三岗和各自的 Agent 统一在 `main` 工作，直接推送，不另建开发分支或 PR。并行工作用独立克隆。先查看 `git status -sb` 和 `git lfs status`，保留他人改动。确认工作区干净且无遗漏的本地提交后，切到 `main`，执行 `git pull --ff-only origin main`。
3. 试运行由主 Agent 记录子代理负责的资产和占用文件；按原流程正式交接时，以资产 ID 创建或认领 GitHub Issue，写明改动路径、占用的共享文件及预计交接点。创建前查同 ID。没有 Issue 权限时在团队共用任务列表认领并在交接记录中写明。一个二进制文件同一时间只有一个写入者。
4. 连贯版优先闭合 P0 玩家操作链；维护旧小样时优先做支持 P0 镜头的最小可测版本。先交灰盒和接口再精修。变更单位、骨架、插槽、输入、命名、引擎版本或公共材质前，记录兼容影响并与下游协调。

## 责任边界

| 岗位 | 主写范围 | 交给下一岗的内容 |
|---|---|---|
| GAME 玩法 | 玩法设计、Unreal 下 Source、输入配置、Content/TWE/Gameplay、Cinematics、Maps/Integration | 输入与状态、交互事件、测试场、集成和录制 |
| CHAR 人物动作 | Blender/Characters、Animations 与对应 Exports、Content/TWE/Characters；笨笨、门框机器人、敌人、外骨骼、武器道具及附着效果 | 骨架、服装、接触点、人物和机器人动作、道具挂点与随角色效果；静态图和动作演示 |
| ENV 场景地编 | 创建并维护唯一 UE 工程、项目描述与基础配置，Blender 机械、载具、场景、组件与对应 Exports、Content/TWE/Environment、Maps/Levels、FX | 静态及可动件、枢轴、环境图层、灯光特效 |
| PM 管理 | Docs、reference、根规则、公共清单、里程碑 | 协调归属、处理冲突、汇总证据与缺口 |

ENV 创建并提交 Unreal/TWE.uproject，记录 UE 版本和插件。GAME 负责玩法设计和实现，拉取该工程后接入输入、测试场和玩法，不另建工程。共享文件由一人集成。ENV 交可旋转轮组和驾驶位，CHAR 交握持动作，GAME 写驾驶逻辑。不可同时改同一车辆蓝图、骨架、关卡或 .blend。遇到二进制冲突保留双方文件版本，由占用者在编辑器中重做整合。禁止强推、批量覆盖、擅自清理他人目录。

## 交付

- 每次推送新增或修改的资产，三岗都要在同一次推送中附上每项资产对应的 **5 秒 MP4**。统一放在根目录 `preview/<场景代号>/<岗位>/<资产ID>.mp4`，含共享件。更新时同步重录。纯文档和无资产变动的维护提交无需视频。
- CHAR 在 ICE、LFT、ORB、COR 四个场景分别交付人物静态正视图、侧视图和对应动作视频。复用骨架也要分别展示各场景的服装和动作。见 [预览要求](preview/README.md)。
- 每次只提交本任务路径，先看 `git diff --cached --stat` 和 `git lfs status`。禁止提交密钥、绝对本机路径、缓存、未获再分发许可的原图、电影片段、商业素材包或未经整理的个人录屏原片。reference 仅用于研究，禁止把参考图导入游戏冒充自制资产。
- 借用 UE、Blender 或其他库资产，先核对来源、许可、修改／视频用途和公开源文件再分发是否允许，记录在交接中。只有视频使用许可的源文件不能入公开仓。见 [资产许可与归属](Docs/Assets/CoreSceneAssets.md)。
- 用编辑器移动 UE 资产并检查引用。不要在资源管理器里直接重命名 .uasset 或 .umap。大文件先查 LFS 属性，新增类型先约定。
- 执行 `python Tools/check.py`，并按 Docs/Production/Review.md 做对应验证。没有运行的检查写“未测”和原因。区分设计、已制作、已导入、已联调、已验收。
- 提交消息示例 `[ENV][ICE-02] 拆分轮组并标记驾驶位`。只更新自己负责的清单行，跨岗改动交 PM 汇总。需交接时按 [交接模板](Docs/Production/Handoff.md) 写明资产 ID、预览、测试和接手人。
- 确认当前分支为 `main`，提交后执行 `git push origin main`。若远端有新提交导致推送被拒，确认工作区干净且本地待推提交均属本次任务，再用 `git pull --rebase origin main` 同步。冲突时先协调，解决后复测再推送。核对远端包含本次提交后释放占用。
- 不把聊天中的设想、镜头合成、临时手调数据写成电影官方设定或实机测试结果。新增设计标注来源、状态与验证方法。

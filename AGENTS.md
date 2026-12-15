# 项目协作规则

适用于本仓库所有人及 Agent。以中文更新文档，代码、目录与资产标识使用 ASCII。开始前再读工作路径内层的 AGENTS.md。

## 每次接手

1. 先读 README、Docs/Production/Plan.md、对应关卡、Docs/Assets/Register.csv 和 reference 对应图板。确认岗位、资产 ID、依赖、镜头、验收条件。没有指定岗位时先从任务路径与已认领记录判断，有重叠才协调。
2. 查看 `git status -sb`、`git branch --show-current`、`git lfs status`。保留其他人的未提交工作。更新前 fetch，干净的 main 只做快进。分支用 `game/ICE-01-drive`、`char/SH-01-body`、`env/COR-01-hall` 等。不同 Agent 在独立工作副本或 worktree 操作。
3. 以资产 ID 创建或认领 GitHub Issue，写明改动路径、占用的共享文件及预计交接点。创建前查同 ID。没有 Issue 权限时在团队共用任务列表认领并在交接记录中写明。一个二进制文件同一时间只有一个写入者。
4. 优先做支持 P0 镜头的最小可测版本。先交灰盒和接口再精修。变更单位、骨架、插槽、输入、命名、引擎版本或公共材质前，记录兼容影响并与下游协调。

## 责任边界

| 岗位 | 主写范围 | 交给下一岗的内容 |
|---|---|---|
| GAME 玩法 | 玩法设计、Unreal 下 Source、输入配置、Content/TWE/Gameplay、Cinematics、Maps/Integration | 输入与状态、交互事件、测试场、集成和录制 |
| CHAR 人物动作 | Blender/Characters、Animations 与对应 Exports、Content/TWE/Characters | 骨架、服装、接触点、四场景人物静态正视图、侧视图和动作演示 |
| ENV 场景地编 | 创建并维护唯一 UE 工程、项目描述与基础配置，Blender 机械、载具、场景、组件与对应 Exports、Content/TWE/Environment、Maps/Levels、FX | 静态及可动件、枢轴、环境图层、灯光特效 |
| PM 管理 | Docs、reference、根规则、公共清单、里程碑 | 协调归属、处理冲突、汇总证据与缺口 |

ENV 创建并提交 Unreal/TWE.uproject，记录 UE 版本和插件。GAME 负责玩法设计和实现，拉取该工程后接入输入、测试场和玩法，不另建工程。共享文件由一人集成。ENV 交可旋转轮组和驾驶位，CHAR 交握持动作，GAME 写驾驶逻辑。不可同时改同一车辆蓝图、骨架、关卡或 .blend。遇到二进制冲突保留双方分支，由占用者在编辑器中重做整合。禁止强推、批量覆盖、擅自清理他人目录。

## 交付

- 每次推送新增或修改的资产，三岗都要在同一次推送中附上每项资产对应的 **5 秒 MP4**。统一放在根目录 `preview/<场景代号>/<岗位>/<资产ID>.mp4`，含共享件。更新时同步重录。纯文档和无资产变动的维护提交无需视频。
- CHAR 在 ICE、LFT、ORB、COR 四个场景分别交付人物静态正视图、侧视图和对应动作视频。复用骨架也要分别展示各场景的服装和动作。见 [预览要求](preview/README.md)。
- 推送前按本批 ID 运行 `python Tools/preview.py --expect ICE-07`（替换示例编号），核对暂存区或待推送提交包含预览，在交接记录和 PR 中列出路径。

- 每次只提交本任务路径，先看 `git diff --cached --stat` 和 `git lfs status`。禁止提交密钥、绝对本机路径、缓存、未获再分发许可的原图、电影片段、商业素材包或未经整理的个人录屏原片。reference 仅用于研究，禁止把参考图导入游戏冒充自制资产。
- 用编辑器移动 UE 资产并检查引用。不要在资源管理器里直接重命名 .uasset 或 .umap。大文件先查 LFS 属性，新增类型先约定。
- 执行 `python Tools/check.py`，并按 Docs/Production/Review.md 做对应验证。没有运行的检查写“未测”和原因。区分设计、已制作、已导入、已联调、已验收。
- 提交消息示例 `[ENV][ICE-02] 拆分轮组并标记驾驶位`。PR 按 .github 模板列出 ID、预览、测试和接手人。只更新自己负责的清单行，跨岗改动交 PM 汇总。合入后释放占用。
- 不把聊天中的设想、镜头合成、临时手调数据写成电影官方设定或实机测试结果。新增设计标注来源、状态与验证方法。

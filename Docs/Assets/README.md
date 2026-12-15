# 资产清单使用说明

**连贯版试运行用 [PilotAssets.csv](PilotAssets.csv)。** 先填能否复用、资产来源／作者、许可、是否可公开源文件以及实际验证状态，再决定定制或替换；目前条目都是待做、待核或后置，不代表已选定外部资产。主 Agent 是集成验收人，任务职责供子代理分派，不需要分阶段找人签收。

旧四关小样打开 [Register.csv](Register.csv)。每行是一份可独立交接的工作，包含实体模型、动作、特效、音频、程序与录制任务。ID 前缀 SH、ICE、LFT、ORB、COR、END 对应共享、冰原、天梯、轨道、地心、片尾。空依赖写 - ，多项用空格分隔。镜头对照 [开场分镜](../Storyboards/Opening.md)。

连贯版先看[核心场景与资产](CoreSceneAssets.md)与[灰盒地图](../Design/MapFlow.md)。ENV 对接门、泊位和场景特效；笨笨、门框机器人、敌人、武器道具与其附着效果由 CHAR 交付，GAME 接触发和状态。沿用下列编号与状态规则，不把新设计标成已交付。

- 对旧清单认领时保留岗位，状态改为制作中，交接记录填 Issue 或记录链接。依赖是最终联调条件，灰盒阶段可先使用同名占位件。
- 状态依次为待认领 → 制作中 → 待联调 → 已联调 → 已验收。受阻改为阻塞并写原因。可延后项标记延期，保留原始编号。
- 名称或范围变更保留 ID。拆分任务新增 ID 并同步依赖、镜头和参考图。执行根目录校验脚本。CSV 使用 UTF-8，不能以本机绝对路径作为交接记录。
- ENV 的 Vehicles、Machinery、Environments、ModularKit 使用同名 Blender 和 Exports 子目录，UE 归 Environment。CHAR 使用 Characters、Animations，UE 归 Characters。FX、Materials、Audio、Cinematics、Gameplay 为引擎工作，分别使用 FX、Environment/Materials、Gameplay/Audio、Cinematics、Gameplay。工具放 Tools。地图按 Unreal 目录说明归属。
- 清单数量与工时不同。优先共享轮组、同一角色骨架和地球视景层。场景岗负载偏高时先用组件复用和远景简化，暂缓 P1/P2。替身必须在记录中标出。

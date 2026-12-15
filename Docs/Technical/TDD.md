# 技术设计 · 接口草案

首轮按 UE 的蓝图组件与关卡实现，是否引入 C++ 在第一次性能采样后决定。以下名称供三岗先行对接，当前无已实现类。引擎版本、平台和插件见 [版本记录](../Production/Versions.md)。

## 工程边界

- ENV 负责创建并提交唯一工程 Unreal/TWE.uproject，维护项目描述、基础配置和插件。项目内统一 /Game/TWE。接入该工程后，GAME 建 L_Integration 与 BP_DemoDirector，ENV 分别维护 L_ICE、L_LFT、L_ORB、L_COR。四张地图可单独 PIE，入口通过选关或关卡跳转加载。先验证一张空关和角色出生，再接内容。
- GAME 在 Gameplay 下维护输入、Pawn、相机、交互接口和测试替身。CHAR 发布 SK_、SKEL_、AN_ 及 ABP_，ENV 发布场景、SM_、材质、FX 及拆件。关卡只放 GAME 的稳定实例，避免地编复制业务逻辑。
- 每关提供 Start、Objective、Reveal、Reset 四种定位点，前缀为关卡代号。以关卡局部原点计算运动，天空和地球可用独立视景层。相机在遮挡或相似轮廓处切换，远景层不参与碰撞。

## 输入与事件

| 建议接口 | 发起者 → 接收方 | 约定与验证 |
|---|---|---|
| IA_Move / IA_Look / IA_Interact / IA_View / IA_Reset | 本地玩家 → 当前 Pawn | 默认 WASD、鼠标、E、V、R。切关先卸旧输入，重置恢复初值 |
| BPI_Interactable.TryUse(actor, point) | GAME → 设备实例 | 校验距离、状态、占用。返回接受或拒绝原因，拒绝时保持原状 |
| OnStageChanged(scene, stage, t) | 导演 → 环境、声音、动作 | t 为本段 0–1 进度。阶段切换仅发一次，绑定后同步当前值 |
| OnContact(hand, anchor, active) | CHAR 动作通知 → GAME | 对齐 ENV 命名锚点，接触窗口内启用 IK，退出或中断释放 |
| SetCameraMode(mode, target) | 玩家或过场 → GAME | Cab、Chase、Detail、Wide、EVA。切镜不改物理速度，返回时恢复视角 |
| ResetScene | GAME → 全部实例 | 清计时器、约束、循环声音和粒子，重置设备、物体速度、相机与输入 |

## 关卡状态

| 场景 | 主链 | 非正常路径 |
|---|---|---|
| ICE | Parked → Rolling → Docked | 越界回最近安全点，停稳才交接 |
| LFT | Locked → Ascending → Alert → Clear | 失败回到 Alert 起点，重试不叠加巡检机 |
| ORB | Anchored → Free → Stabilized | 越界软回收，重进时清角速度 |
| COR | Idle → Connected → Unlocked → Spooling → Running | 未解锁拒绝启动，连续输入不重复点火 |

## 首次技术验证

1. 用标准方块、手部占位和单拉杆走通输入、接触、反馈、重置。记录坐标和比例结果。
2. 冰原比较干燥与低附着路段同速度制动。升空段固定舱体，驱动窗外高度曲线和舱内扰动。轨道段用局部无重力运动，松键保留惯性。地心用一条主时间轴派发机械阶段。
3. 游戏相机和 Sequencer 分开录。接管时存控制器和视角，过场跳过后恢复。录屏前在目标机器记录引擎、GPU、分辨率、帧率及帧时间峰值。首轮试 1080p/30，低于预算优先减少远景更新、阴影和半透明叠层。
4. 先锁角色尺度和构图，再做重复件实例化、灯光与碰撞简化。只有测得瓶颈才增加插件或重写底层。

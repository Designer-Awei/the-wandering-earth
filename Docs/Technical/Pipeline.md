# 从 Blender 到 UE

## 交付链

源文件 Blender/分类/关卡/ → 交换文件 Exports/分类/关卡/ → UE 的 Content/TWE/岗位目录/关卡/。共享件使用 SH。示例为 ICE-02 的 Blender/Vehicles/ICE/ICE_02_Cab.blend → Exports/Vehicles/ICE/ICE_02_Cab.fbx → /Game/TWE/Environment/ICE/SM_ICE_02_Cab。子件后缀保留稳定名称，ID 中短横线转下划线。

1. Blender 公制建模，1 单位按 1 m 设计。先交 1 m 立方体、1.8 m 人形和朝前箭头。UE 验收边长 100 cm、角色 180 cm、前向 +X、上方 +Z。以上为测试标尺。记录成功的导出预设，避免导入和导出两端重复缩放。
2. 静态件应用旋转与缩放，确认法线、UV、材质槽和碰撞。可动轮、门、锁扣、拉杆分别以真实轴心做原点。机械单位用 cm、角度用度，注明局部轴、最小最大值和回零姿态。
3. CHAR 先冻结 Root、参考姿势、骨骼名及层级。交单段 FBX 动作、帧区间、采样帧率、循环点、接触帧和根运动说明。默认试 30 fps，移动由 GAME 驱动，特殊根运动需联调。绑定后禁止单独缩放骨架。
4. 用 FBX 试传静态件、骨架和动画。只导出选中物，去掉测试灯、相机和无关骨骼。贴图使用相对路径，BaseColor 按 sRGB，Normal 与打包 ORM 按数据导入，ORM 的 RGB 依次为遮蔽、粗糙度、金属度。重导前保留原槽位和枢轴。
5. 首批握持点采用 Seat_Driver、Grip_L、Grip_R、Rail_01、Lever_01、Port_01。ENV 提供锚点位置与朝向，CHAR 对齐手掌和坐姿，GAME 在测试场切换输入。没有可用骨架时用位置标记先验收。
6. 首次导入检查材质、碰撞、骨骼比例、动画首尾、左右手和引用。替换源件后再重导一次，确认蓝图、材质实例和插槽不丢失。按 [交接模板](../Production/Handoff.md) 留证。

## 预览交付

三岗推送时，按资产 ID 同批提交对应 5 秒 MP4，CHAR 另交四场景人物正视图、侧视图和动作。详见 [preview](../../preview/README.md)。Captures/ 留作原始录制，选好的预览放在仓库根目录 preview/ 并走 Git LFS。

## 命名与版本

静态网格 SM_、骨骼网格 SK_、骨架 SKEL_、动画 AN_、动画蓝图 ABP_、材质 M_、实例 MI_、贴图 T_、通用蓝图 BP_、关卡 L_、序列 LS_。UE 资产不加 final、日期和人员名。版本保留在 Git。源件、交换件和引擎件通过 ID 相连，临时导出只放 Exports/_scratch/。

公共库禁止提交无再分发权的资源。需要第三方依赖时记录来源、版本、获取方式、许可状态、替代灰盒，个人包放 LocalOnly/。提交前用 `git check-attr filter -- 路径` 核实大文件。新增商业插件单独评估，勿忽略必需的运行时二进制。

# RBT ARM 01 · 来源与修改记录

英文许可原文与本记录一起分发。上游项目的作者名单、包描述、变更记录与运动学定义保存在 [Sources](Sources) 中。

## 第三方内容

上游为 ROS-Industrial 社区维护的 [abb_irb6700_support 1.5.0](https://github.com/ros-industrial/abb/tree/45f4769d826cf3ac62a65495f2db67b78b0c81df/abb_irb6700_support)，采用 IRB 6700 200/2.60 版本。提交号为 `45f4769d826cf3ac62a65495f2db67b78b0c81df`。包作者为 Michael Ripperger 与 Levi Armstrong (SwRI)，由 ROS-Industrial community 维护。

[原包清单](Sources/abb_irb6700_support/package.xml) 明确将三维模型列入本包，许可标识为 Apache-2.0。[包目录内的许可全文](Sources/abb_irb6700_support/LICENSE) 和 [ROS 包索引](https://index.ros.org/p/abb_irb6700_support/) 相符。锁定版本的仓库根目录、本包和网格子目录均未检出单列的 NOTICE 或针对这 9 个可视网格的例外许可。核对范围仅限此次采用的版本。许可条件见 [Apache License 2.0 正文](https://www.apache.org/licenses/LICENSE-2.0)。

[来源清单](Sources/sources.json) 记录了每个原件的固定链接、字节数和 SHA-256。下载时逐文件按 Git blob 校验。采用的原始数据包括下列项目。

- `meshes/irb6700/visual` 下的 base_link、link_1、link_5、link_6、cylinder、piston 六个 STL。
- `meshes/irb6700_200_260/visual` 下的 link_2、link_3、link_4 三个 STL。
- [关节描述文件](Sources/abb_irb6700_support/urdf/irb6700_200_260_macro.xacro) 中的六轴原点、轴向、活动范围和速度上限。动画与管线随动算法为此次重新设计。

## 派生文件及变更

以下说明适用于 SK_RBT_ARM_01.blend、SK_RBT_ARM_01.fbx、AN_RBT_ARM_01_Service.fbx、Textures 下的材质、其 UE 转换件和渲染图。上述游戏资产均已经修改，不能当作原厂 CAD、原厂设备规格、控制程序或厂商宣传资料。

- 在网格上移除底座接线盒顶面、肘部后盖、腕部双面的四处原厂浮雕并重新布面。删除焊接重复点、退化狭面及不适合切线空间的极薄三角面。新接线盒检修盖、铰链、把手和相关牌贴独立制作。
- 添加隔振底架、锚固件、角度环、减速机、油路维护块、电气面板、护罩、风道、轴承、夹持头、线性滑块、衬垫、双孔径视觉模组和线束。外观型号、图形和号牌仅作本作品识别。
- 重新展开 UV，基于几何表面、边缘及局部遮蔽生成涂装、合金、金属加工纹、织物护套、成型橡胶与仪表纹理。全部贴图均为此次生成的游戏材质。未打包网络照片、厂商贴图、第三方标志、商业字体或电影素材。
- 关节与控制骨架按游戏用途重建。配重缸和推杆根据铰点解析闭合。夹爪行程、末端贴合回转及 5 段线束随动均为新设计，逐帧烘焙为 30 fps 骨骼动画。
- 改用米制编辑空间与厘米制 FBX，导出骨骼网格和独立动画。只在工作缓存中保留复现所需的原始工业几何。分发包不含其未加工 STL。

## 随附声明

Modified work derived from ROS-Industrial abb_irb6700_support 1.5.0 by Michael Ripperger and Levi Armstrong (SwRI), distributed under Apache License 2.0. The visual meshes and kinematic data were adapted for a fictional game asset. Changes include removal of manufacturer reliefs, newly designed hardware, UVs, physically based material maps, a new skeleton and an original baked animation. The corresponding license is included in Sources/abb_irb6700_support/LICENSE.

继续分发上述派生文件时，保留随附的英文许可原文、适用的上游声明和本修改说明。此处所列的原始厂牌和型号仅用于标识来源。Apache 许可第 6 条对商标另有说明，本项目不声称获得原厂的商标使用权、背书或工程认证。

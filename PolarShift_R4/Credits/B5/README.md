# 环境美术素材记录

本目录与 Unreal 工程使用同一批纹理。机位对照只在本机工作区保存。团队参考图、原片帧、商店截图和项目外的整段影像均未导入关卡。外部彩色纹理、法线与环境光源保留原文件字节，统一重命名。高程测量值经重采样，用于生成独立的地形网格和遮罩。分发工程或画面时请保留对应署名、来源、许可和改动说明。

## 行星观测数据

| 文件与用途 | 署名、来源、许可 | UE 处理与使用位置 |
| --- | --- | --- |
| T_ORB_Earth.jpg | NASA Earth Observatory / Goddard Space Flight Center, *The Blue Marble*. Dbenbenn 组合版，[Wikimedia Commons 文件页](https://commons.wikimedia.org/wiki/File:Whole_world_-_land_and_oceans.jpg) 标明公共领域 | 球面 UV，独立陆海反射、夜侧照明、透视投影。ORB-03、LFT-03、COR-08 |
| T_ORB_Clouds_Mask.jpg、T_ORB_Night.jpg | Solar System Scope, *Earth Clouds* 及 *Earth Night Map* 8K，基于 NASA 数据。[下载和作者说明](https://www.solarsystemscope.com/textures/) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | 云密度遮罩、独立云壳、夜面自发光。ORB-03、LFT-03、COR-08 |
| T_ORB_Jupiter.png | NASA / JPL-Caltech / SSI / Southwest Research Institute / Malin Space Science Systems / Italian Space Agency (ASI) / Italian National Institute for Astrophysics (INAF) / JIRAM / Björn Jónsson, [Merged Cassini and Juno global map of Jupiter](https://www.planetary.org/space-images/merged-cassini-and-juno) · [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) | 扁球投影、昼夜交界线和高层氨霾。ORB-03 |
| T_ORB_Perijove.jpg、T_ORB_Vortex.jpg | NASA/JPL-Caltech/SwRI/MSSS. Image processing by Kevin M. Gill (CC BY). [PIA21984](https://www.jpl.nasa.gov/images/pia21984-intricate-clouds-of-jupiter/) · [PIA21978](https://www.jpl.nasa.gov/images/pia21978-jupiters-swirling-cloud-formations/) | 局部风暴的法向投影、重合区遮罩和暖色重照明。ORB-03 |
| T_ORB_Lunar.tif、T_ORB_Altimetry_Mask.tif | NASA's Scientific Visualization Studio / Ernie Wright, Lunar Reconnaissance Orbiter (LROC / LOLA), [CGI Moon Kit](https://svs.gsfc.nasa.gov/4720/)。[NASA 媒体使用说明](https://www.nasa.gov/nasa-brand-center/images-and-media/) | 8192 × 4096 反照率与 5760 × 2880 的 16 位高程，利用相邻高程差计算掠射光。撞击坑、裂隙、撞击碎石及尘埃为本项目的虚构内容。ORB-03 |

画面的行星半径、距离、曝光、位置和引力流是镜头设计。没有把这些数值用于天体轨道模拟。以上机构及作者未参与或背书本项目。

## 环境与表面

[Poly Haven](https://polyhaven.com/) 依 [CC0](https://polyhaven.com/license) 提供以下资产。文件级地址和原始 MD5 见 [PolyHaven.json](PolyHaven.json)。命名中的 Grain 为法线，Mask 为线性数据，Color 为 sRGB。HDRI 由 UE 以环境立方体导入。

| 来源 | 目录前缀 | 使用位置 |
| --- | --- | --- |
| [Rock Face 03](https://polyhaven.com/a/rock_face_03) | T_PH_Moraine | ICE-08、LFT-02、ORB-03，山脊岩层和碎石。LFT-02 的崖壁单独使用同套法线和环境遮蔽贴图 |
| [Snow Floor](https://polyhaven.com/a/snow_floor) | T_PH_Grit | ICE-03、LFT-02、ORB-03，硬质雪面与含冰碎石 |
| [Snow 02](https://polyhaven.com/a/snow_02) | T_PH_Powder | ICE-01 至 ICE-04、ICE-08、ICE-09、LFT-02，表面积雪和雪地层 |
| [Rusty Painted Metal](https://polyhaven.com/a/rusty_painted_metal) | T_PH_Stain | SH-05，机械、车辆与管线的锈蚀 |
| [Metal Plate 02](https://polyhaven.com/a/metal_plate_02) | T_PH_Patina | SH-05，共用金属微表面与磨损层 |
| [Snow Field](https://polyhaven.com/a/snow_field) | T_PH_Snowfield | ICE-04、LFT-01 等，天空照明和反射 |
| [Evening Road 01 (Pure Sky)](https://polyhaven.com/a/evening_road_01_puresky) | T_PH_Dusk | LFT-03，接近云顶时的太阳和天空亮度分布 |
| [Denim Fabric](https://polyhaven.com/a/denim_fabric) | T_PH_Twill | LFT-01、LFT-02，布料织纹、织带与手套 |
| [Fabric Leather 02](https://polyhaven.com/a/fabric_leather_02) | T_PH_Hide | LFT-01、LFT-02，座椅、肩部衬垫与掌面 |

## B4 陆上转运站

[USGS 3D Elevation Program](https://www.usgs.gov/3d-elevation-program/about-3dep-products-services) 的 [1 角秒高程数据 n49w122](https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/1/TIFF/current/n49w122/USGS_1_n49w122.tif) 用于山脊和沟谷。项目对原始高程值做了裁切、旋转、比例调整、开挖及地形塑造，基地位置与路网为虚构。原始文件 SHA-256 保存在 `Tools/ENV/cirque_data.py`。默认读取 `Data/LFT_Elevation.npz`，离线生成 `LFT_Valley.npz`、`T_LFT_Catchment_Mask.png`、`T_LFT_Basalt_Mask.png` 和 `T_LFT_Roads_Mask.png`。三张数据贴图记录积雪、低角度日照、地形法线、道路和设备投影。

## 本项目制作

- 机械设备、舱室、车辆、工业结构、星体壳层与碎片由 Tools/ENV 下的 Blender 脚本制作。位置、插槽和父子关系记录于同目录的 Data。
- SH-05 的漆面、传感器图形、警告标识、磨损和噪声场，以及 ORB-02 的光伏单元、ORB-03 的云层细节、离散星野、气流、面罩取景图和 LFT-03 的三维噪声查找表由同目录脚本生成。界面仅是环境取景示范。图形生成在本机调用字体，交付物只含烘焙后的标签和屏幕图案。
- 电影和游戏只用于判断材质、构图与光影。预览为本项目工程输出，镜头运动由独立的编辑器脚本驱动。场景和工业编号不代表电影官方设定。

# 《流浪地球》远征 · B5F01 开发文件

这份公开快照收录 4,381 份工程文件、脚本和制作素材，展开后约 5.90 GB。**公开工程缺少部分依赖，不能单独还原发行版。** 想直接玩游戏，请从 [Releases](https://github.com/Designer-Awei/the-wandering-earth/releases) 下载。

## 从哪里开始

| 想看什么 | 建议打开 |
| --- | --- |
| 第一人称输入、角色控制和交互 | [主角蓝图文本](ExpeditionForge_R4/Data/Logic/BP_PS_Pilot.source.txt) · [UE 蓝图](PolarShift_R4/Content/Polar/Logic/BP_PS_Pilot.uasset) |
| 卸货、战斗和引导 | [货运升降装置](ExpeditionForge_R4/UE/freight_lift.py) · [前线逻辑](ExpeditionForge_R4/UE/rg_front.py) · [界面脚本](ExpeditionForge_R4/UE/field_hud.py) |
| 太空电梯 | [乘员状态机文本](ExpeditionForge_R4/Data/Logic/BP_LFT_Traveller.source.txt) · [B5 地图](PolarShift_R4/Content/TWE/B5/Maps/Levels/L_LFT.umap) · [升空序列](PolarShift_R4/Content/TWE/B5/Environment/LFT/LS_LFT_Ascent.uasset) · [Blender 装配](B5_Lift/Blender/Assemblies/LFT/B5_Assembly.blend) |
| 制作图形和声音 | [场景](TWE_Scenes) · [电梯](B5_Lift) · [人物](CharacterLab) · [道具](ExpeditionForge_R4/Art) · [音效](ExpeditionForge_R4/SoundLab) |
| 游戏启动、输入和打包 | [UE 5.9 工程](PolarShift_R4/PolarShift.uproject) · [配置](PolarShift_R4/Config) · [主线地图](PolarShift_R4/Content/Polar/Maps) |

游戏运行逻辑使用蓝图。可以先读 [23 份蓝图文本](ExpeditionForge_R4/Data/Logic) 和 [UE 生成脚本](ExpeditionForge_R4/UE)。主线入口是 `/Game/Polar/Maps/L_Road`。工程中有几张同名电梯地图，请以完整包路径区分，保留 [DefaultGame.ini](PolarShift_R4/Config/DefaultGame.ini) 中的 Cook 路径。

## 获取文件

先安装 Git 和 Git LFS。用下面的命令取得实际大文件，并校验清单。最后一步需要 Python 3.9 或更新版本，校验在本机完成。

```sh
git clone https://github.com/Designer-Awei/the-wandering-earth.git
cd the-wandering-earth
git lfs install --local
git lfs pull
python Tools/verify_source.py
```

[SourceFiles.csv](SourceFiles.csv) 记录本次公开的 4,381 份开发文件的路径、字节数和 SHA-256，统计不含仓库首页、Git 配置、工具及索引本身。8 个大文件使用 Git LFS，清单校验的是实际内容。如遇 `LFS pointer only`，请先确认已下载大文件。

## 查找制作源件

从 [AssetSources.csv](AssetSources.csv) 搜索 UE 包名，可以查到 1,126 条导入对应关系，涉及 983 份独立源件。多个包可能使用同一份源件。公开文件中有 596 份 FBX、51 份可编辑 Blender 文件、144 份图片与环境贴图、243 份游戏 WAV 和 101 份经来源清单核对的 CC0 录音。

- `original bytes` 表示制作源文件的字节与 UE 导入记录中的 MD5 一致。
- `path-only edit` 表示原件校验通过后，在 FBX 副本里去除了制作机路径，保留模型数据。公开文件的 SHA-256 见文件清单。
- 部分 UE 包已由编辑器另存以清理导入路径。部分 Blender 工程重建了纹理引用并移除了未核对的内嵌内容。需要重新导入时，按对应表指定本机文件。没有匹配到源件的包不使用同名文件推测替代。

制作脚本按原工程的相对目录读取文件。Windows 下可用 `POLAR_UE_ENGINE` 指定 UE 5.9 的 Engine 目录，用 `POLAR_BLENDER` 指定 Blender 可执行文件。开发时请先复制工程。脚本会写入工程，有些步骤还依赖未公开的制作工具和源素材。在依赖缺失的情况下，请勿覆盖保存原蓝图和地图。

## 未收录的内容

B5F01 的 2,426 份游戏内容文件中，本次收录 2,198 个 `.uasset` 和 20 张地图。其余 208 份留在本地，包括成片、电影配音、含内部通联录音的音频、特定影视造型与标识、授权待核对的图像和动作，以及仍有制作机路径的两份网格。蓝图和关卡中可能保留这些资源的引用。存档、密钥、缓存、原始评审录像、独立字体和语音模型也未收录。

## 来源与许可

- [角色、动作、声音和语音](PolarShift_R4/Credits/README.md) · [声音来源](PolarShift_R4/Credits/Sound_R4.csv) · [机械臂和巡检设备](PolarShift_R4/Credits/MACHINES.md)
- [环境美术](PolarShift_R4/Credits/ENV.md) · [B5 环境和行星纹理](PolarShift_R4/Credits/B5/README.md) · [轨道勘测记录](PolarShift_R4/Credits/B5/LFT_OrbitalSurvey.json)
- [近地点](PolarShift_R4/Credits/Perigee.md) · [远地点](PolarShift_R4/Credits/Apogee.md)

来源记录覆盖完整游戏的制作过程，可能提及未随公开仓库提供的素材。公开查看不等于对全部内容统一授予开源或商业使用许可。团队制作内容的权利归各自作者，第三方材料遵循各自的许可与署名条件。游戏为非商业同人作品，与影片制作方无隶属关系。

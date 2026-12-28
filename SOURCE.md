# 《流浪地球》远征 · 工程公开部分

这份快照对应 Windows 版 B5F01。要试玩，请使用 [Releases](https://github.com/Designer-Awei/the-wandering-earth/releases) 的安装包。

**这里公开的是部分开发文件。** 完整游戏依赖未随仓库分发的素材、导入文件和制作工具。直接打开项目可能出现缺失引用，无法仅用仓库内容还原发行包。不要在缺少依赖时覆盖保存地图或蓝图。

## 从哪里读起

| 目录 | 内容 |
| --- | --- |
| [PolarShift_R4](PolarShift_R4) | UE 5.9 工程描述和渲染、输入、打包配置。主线入口为 `/Game/Polar/Maps/L_Road` |
| [ExpeditionForge_R4/Data/Logic](ExpeditionForge_R4/Data/Logic) | 导出的蓝图逻辑文本，可直接搜索和阅读。建议从 [BP_PS_Pilot](ExpeditionForge_R4/Data/Logic/BP_PS_Pilot.source.txt) 和 [BP_LFT_Traveller](ExpeditionForge_R4/Data/Logic/BP_LFT_Traveller.source.txt) 看起 |
| [ExpeditionForge_R4/UE](ExpeditionForge_R4/UE) | 关卡装配、玩法、界面、交互与测试脚本，在 Unreal 编辑器的 Python 环境中使用 |
| [ExpeditionForge_R4/Art](ExpeditionForge_R4/Art) | 模型、装配、材质与动作制作程序。部分步骤需要 Blender |
| [PolarShift_R4/Credits](PolarShift_R4/Credits) | 环境、人物与声音的来源、署名和修改记录。记录也涉及完整版本中的未收录素材 |

制作脚本按原工程的相对目录读取文件。先在独立副本中检查脚本入口与依赖。Windows 下可通过 `POLAR_UE_ENGINE` 指定 UE 5.9 的 Engine 目录，通过 `POLAR_BLENDER` 指定 Blender 可执行文件。`host.py` 用于开发和构建，会写入工程，不是游戏启动器。

## 范围与权利

保留电影片段、原声和配音、特定角色的造型还原、授权范围未核实的上游素材及相关衍生文件于本地。脚本或关卡中的名称与路径仅表示原工程的依赖关系。缓存、个人配置、存档、原始评审录像与发行凭据均不收录。

公开查看不等于对全部内容统一授予开源或商业使用许可。团队制作内容的权利归各自作者，第三方材料遵循各自的许可与署名条件。游戏为非商业同人作品，与影片制作方无隶属关系。

# UE 工作区

先读根规则和 Docs/Technical/TDD.md。ENV 负责创建并提交唯一的 Unreal/TWE.uproject，维护项目描述、插件及引擎基础配置。GAME 在该工程内负责玩法设计、输入配置与集成图，不另建工程。共享配置先协调再改。ENV 保有四张环境关卡和构件，不在关卡蓝图重复写核心逻辑。CHAR 维护骨架和动画蓝图，重导骨架前通知所有引用者。

用 UE 编辑器修复重定向并检查引用。提交前关闭编辑器，逐项检查被改写的包，排除无关重保存。若生成 ExternalActors 或 ExternalObjects，随对应关卡一起交付。不要将 .gitkeep 导入成资产，目录有真实文件时可移除占位。资产更新同批推送 5 秒 MP4 到 [根目录预览库](../preview/README.md)。

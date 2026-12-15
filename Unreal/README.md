# UE 工程根目录

预留唯一 TWE.uproject 的位置。尚未创建引擎工程，不能直接运行。**ENV 地编负责人**创建工程，保留已提交规则与子目录。ENV 提交工程和版本、插件清单，GAME 与 CHAR 拉取后在另一台机器打开验证。GAME 只在此工程内接入玩法，不创建第二个工程。

- Content/TWE/Gameplay、Cinematics、Maps/Integration 由 GAME 负责。
- Content/TWE/Characters 由 CHAR 负责。
- Content/TWE/Environment、FX、Maps/Levels 由 ENV 负责。

检查 [技术接口](../Docs/Technical/TDD.md) 与 [版本记录](../Docs/Production/Versions.md)。

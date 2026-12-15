# 项目资产预览

每人把新增或更新资产的 **5 秒 MP4** 随资产一起推送。按场景和岗位点开下方目录，直接看图或播放视频。

| 场景 | 人物与动作 | 玩法 | 地编 | 人物动作必交镜头 |
|---|---|---|---|---|
| 冰原远征 | [ICE / CHAR](ICE/CHAR/) | [GAME](ICE/GAME/) | [ENV](ICE/ENV/) | ICE-06 坐姿转向、回正 |
| 天梯危机 | [LFT / CHAR](LFT/CHAR/) | [GAME](LFT/GAME/) | [ENV](LFT/ENV/) | LFT-05 失衡、抓扶、站稳 |
| 地球之外 | [ORB / CHAR](ORB/CHAR/) | [GAME](ORB/GAME/) | [ENV](ORB/ENV/) | ORB-05 推离、漂浮、稳定 |
| 行星之心 | [COR / CHAR](COR/CHAR/) | [GAME](COR/GAME/) | [ENV](COR/ENV/) | COR-05 接入、解锁、拉杆 |
| 共享资产 | [SH / CHAR](SH/CHAR/) | [GAME](SH/GAME/) | [ENV](SH/ENV/) | 共用骨架测试 |
| 片尾 | — | [END / GAME](END/GAME/) | — | — |

玩法展示操作和反馈，地编展示场景或模型。人物岗在四个场景各放一套人物静态正视图、侧视图和相应动作视频。文件名可参考 [资产表](../Docs/Assets/Register.csv)，例如冰原场景按下列方式放置。

```text
preview/ICE/
  CHAR/front.png
  CHAR/side.png
  CHAR/ICE-05.mp4    驾驶员造型
  CHAR/ICE-06.mp4    转向动作
  ENV/ICE-01.mp4     运载车
  GAME/ICE-07.mp4    驾驶与制动
```

预览文件走 Git LFS。若本地只有指针文件，执行 `git lfs pull` 获取原文件。

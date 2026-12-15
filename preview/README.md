# 项目资产预览

拉取最新提交和 Git LFS 文件后，可按场景直接打开下方目录。在仓库根目录执行 `python Tools/preview.py`，双击生成的 `preview/gallery.local.html` 即可同页查看正侧视图与视频。每次拉取后重新运行即可刷新。网页仅在本机生成，不用合并团队成员的索引。

| 场景 | 人物与动作 | 玩法 | 地编 | 人物动作必交镜头 |
|---|---|---|---|---|
| 冰原远征 | [ICE / CHAR](ICE/CHAR/) | [GAME](ICE/GAME/) | [ENV](ICE/ENV/) | ICE-06 坐姿转向、回正 |
| 天梯危机 | [LFT / CHAR](LFT/CHAR/) | [GAME](LFT/GAME/) | [ENV](LFT/ENV/) | LFT-05 失衡、抓扶、站稳 |
| 地球之外 | [ORB / CHAR](ORB/CHAR/) | [GAME](ORB/GAME/) | [ENV](ORB/ENV/) | ORB-05 推离、漂浮、稳定 |
| 行星之心 | [COR / CHAR](COR/CHAR/) | [GAME](COR/GAME/) | [ENV](COR/ENV/) | COR-05 接入、解锁、拉杆 |
| 共享资产 | [SH / CHAR](SH/CHAR/) | [GAME](SH/GAME/) | [ENV](SH/ENV/) | 共用骨架测试 |
| 片尾 | — | [END / GAME](END/GAME/) | — | — |

## 每次资产推送

- 新增或更新哪项资产，就在同一次推送中提交该 ID 的 **5 秒 MP4**。命名采用 `preview/<代号>/<岗位>/<资产ID>.mp4`。以 [资产表](../Docs/Assets/Register.csv) 的 ID 前缀和岗位确定路径。沿用文件名覆盖旧版，历史版本留在 Git。纯文档变更无需视频。
- GAME 录一次输入到反馈，ENV 展示主体比例和运动，静态件可用转台或绕拍，CHAR 录该场景人物的完整关键动作。标清 UE 实机、引擎过场或 Blender 预览。建议 H.264、1080p、30 fps 共 150 帧。可在 Blender 直接出片。
- **四个场景分别验收人物**。每个场景的 CHAR/ 放全身静态正视图 `front.png`、侧视图 `side.png` 和该场景对应动作的 5 秒 MP4。保持相同站姿、比例、光照和场景服装，使用正交视图，避免遮挡。人物外观变更同步替换两张图。额外人物用独立资产 ID 和同名子目录另列说明。不可仅在 SH/ 放一套图代替四场景。
- 人物模型与动作分开提交时，模型首交附正侧视图和模型视频，动作交付附对应动作视频。整个场景的 CHAR 交付须同时具备两张图和动作视频。原始录屏放 Captures/，参考资料放 reference/，不混入预览目录。

以冰原为例，三岗可独立更新各自文件。

```text
preview/ICE/
  CHAR/front.png
  CHAR/side.png
  CHAR/ICE-05.mp4    驾驶员造型
  CHAR/ICE-06.mp4    转向动作
  ENV/ICE-01.mp4     运载车
  GAME/ICE-07.mp4    驾驶与制动
```

## 推送前检查

在根目录运行 `python Tools/preview.py --expect ICE-05 ICE-06`，把示例替换成本批资产 ID。使用 ffprobe 检查视频流、MP4 容器和时长（编码容差 ±0.05 秒），并检查场景人物正侧视图。四场景动作总验收可运行 `python Tools/preview.py --expect ICE-06 LFT-05 ORB-05 COR-05`。

工具读取工作区，不能判断预览是否反映最新改动。手动对照本次变更、画面与视角，检查 `git diff --cached --stat`、`git lfs status` 并在 PR 贴上相对路径。预览通过 LFS 保存，GitHub 无法直接播放时在本地执行 `git lfs pull` 后查看。

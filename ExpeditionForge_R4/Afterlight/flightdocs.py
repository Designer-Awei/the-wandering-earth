"""Bundle only verified user-facing guidance. Preserve any simultaneous team edits."""
import json
from flight import *
from pathlib import Path
PREVIOUS={
    LIVE/'README.md':'f185fa720675e3ac837df8b899cbe1efd9c217fd37ec2848b048ca86814154c1',
    LIVE/'Docs/Station07.md':'3b77f06cf09340d12d9ba9f8ed717b9590b3da1e95030f02679e9009ff2b3002',
    LIVE/'Docs/Walkthrough.md':'ae462b1de4864ded4ec7678ca840f020ffabd38b430e21be6dd579cea549ca0e',
    C/'Production.md':'015fafa20e4f10708b3bb77c1b016cad1e77063acc5d86065ede420484334786',
    LIVE/'Docs/Interface.md':None}
def interface(test):
    return '''# 远征 · 局内读数与定位

[主工程说明](../README.md)　·　[同机位实机对照](../../ExpeditionForge_R4/Afterlight/Review/Expedition-R4/index.html)　·　[离线对照包](../../ExpeditionForge_R4/Afterlight/Review/Expedition-R4-Review.zip)

把注意力放在眼前的路、舱门和队友。需要路线时按住 **Tab** 查看当前位置和方向。松开后短时间内会投出单个目标标记。停留且没有推进时，方向提示也会短暂出现。**F1** 或 **H** 打开当前场景的操作手册。**F2** 切换精简显示。主线里的字幕、活动准星和紧急制动提示仍会保留。

| 场景 | 看哪里 |
| --- | --- |
| 雪原公路 | 左侧圆表显示车速。转头或切到车外后，需要判断车速时才在视野中补显。停稳后再看下车提示。 |
| 基站货场 | 青色圆环标明同伴。尖角和橙红轮廓提示威胁。装备上的背光字窗显示余量，受击时可见方向和生命读数。检修通道里的交互提示跟随当前端子，转身后消失。 |
| B4 上行 | 走到 07A 才能入座。看到搭扣后按住空格，系紧再看舷窗。升空时可自由观景，靠站开门后才会提示解带。 |
| 轨道站 | 内外闸的门环显示联锁状态，均压时看门边的 kPa 表。转身离开门扇时通行提示收起。高速接近障碍时，用制动提示和估算距离判断余量。 |
| 舱外 | 设备左侧显示余量，中央触点和右侧机构显示蓄能、复位。变焦裁掉台面时才在视野内补显。空仓后按当前提示离座。未解除的节点和暴露的反应堆按实际状态交接。 |
| 救援与返程 | 接入值守员以后，等待同伴通过外闸。返程座位为 08A，安全带自动扣紧。返程地图中，座位和过道的登舱触发位置分开标记。 |
| 检修廊和控制台 | 跟随现场铭牌进入控制室。点火后可到调度台选择航段。将指针移入目标区、松手回稳，确认键亮起时再锁定。也可以直接走到观景台进入尾声。 |
| 基地转运、舱外接驳和四处观景点 | 仅在能操作时显示当前交互。进入固定机位后让出画面，按 F1 或 H 查看场景手册。 |

## 核对方法

主线与补充操作使用 UE 5.9、DirectX 12 和隔离的验证存档。先重放同一套键鼠输入，再按关卡和局部帧号核对前后画面。主线使用 1920×1080。另在 1280×720 检查气闸通联，在 2560×1440 检查返程座位图，在 2560×1080 检查舱门与制动。旧版独立升舱地图仅在编辑工程中验证，主线使用 B4。

在实机对照页上拖动分屏线，按空格切换前后版本，按左右方向键切换时刻。操作录像为静音实机逐帧输出。在其他电脑上查看时请解压整个离线对照包，打开其中的 index.html。

本次主线七段流程共通过 '''+str(test['summary']['passed'])+''' 项检查。[对照清单](../../ExpeditionForge_R4/Afterlight/Review/Expedition-R4/evidence.json) 包含 '''+str(test['pairs'])+''' 组同机位对照及其他单帧检查。回放按固定时间步推进，用于核对交互时点。片尾另有实时播放检查。未测试实物手柄、HDR 和多显示器。按项目要求，本轮不改训练场。

[转身与闸门](../../ExpeditionForge_R4/Afterlight/Review/Expedition-R4/Turn.mp4)　·　[定位与查阅](../../ExpeditionForge_R4/Afterlight/Review/Expedition-R4/Locate.mp4)　·　[护盾仍在时离座](../../ExpeditionForge_R4/Afterlight/Review/Expedition-R4/Shield.mp4)　·　[护盾解除后离座](../../ExpeditionForge_R4/Afterlight/Review/Expedition-R4/Exposed.mp4)
'''
def prepare(tag,proposal):
    folder=publish.CASE/tag/'Notes'
    docs={}
    for p,prev in PREVIOUS.items():
        assert publish.hashed(p)==prev,p
        rel=p.relative_to(W).as_posix()
        dst=folder/rel
        if prev:s=p.read_text(encoding='utf8')
        if p.name=='Interface.md':
            s=interface(read(C/'Review/Expedition-R4/evidence.json'))
        elif p.name=='README.md':
            a=s.index('**直达站外战斗**');b=s.index('在 Windows 上双击',a)
            s=s[:a]+'''**独立运行版**　双击 [从雪原全屏开始](../PolarShift_Play_R4/Play_Fullscreen.cmd)，或直接进入 [基站](../PolarShift_Play_R4/Play_Base_Fullscreen.cmd)、[空间站](../PolarShift_Play_R4/Play_Orbit_Fullscreen.cmd)、[片尾](../PolarShift_Play_R4/Play_Ending_Fullscreen.cmd)。三个直达入口共用独立试玩槽。

**局内界面**　在可自由行动时按住 Tab 定位，按 F1 或 H 查看手册。[各场景读数](Docs/Interface.md)　·　[前后对照和操作录像](../ExpeditionForge_R4/Afterlight/Review/Expedition-R4/index.html)

**工程直达**　[空间站](Play_Orbit_Fullscreen.cmd) 和 [片尾](Play_Ending_Fullscreen.cmd) 使用独立试玩槽。[基站](Play_Base_Fullscreen.cmd) 沿用工程原来的主线入口。[轨道站说明](Docs/Station07.md)

'''+s[b:]
            s=s.replace('**本机性能**','**早期版本性能记录**').replace('完整攻略与卡关处理','流程与卡关处理').replace('实测记录与限制','B4 初次接入记录与限制')
        elif p.name=='Station07.md':
            lines=s.splitlines()
            changes={10:'2. 出舱后找「07 轨道炮座」。位置不明确时，按住 **Tab** 查看外闸、炮座和维护台的相对位置。',
                11:'3. 靠近并面向设备时才会出现接管提示。进入炮位后可随时按 **F1** 查看该设备的读数说明。',
                25:'设备左侧为余量字窗，右侧显示当前状态。I、II、III 三组触点显示蓄能过程，回程机构表示复位。台面被裁掉后，必要读数临时移到瞄圈旁。空仓且可以离座时，视野中只给一个操作。',
                27:'现场目标使用颜色和形状区分。界面根据真实状态选取一个有效的方向。节点全部断开后才接手反应堆标记，离座后继续追踪有效目标。可在[实机对照](../../ExpeditionForge_R4/Afterlight/Review/Expedition-R4/index.html)中观看两种结果。',
                57:'## 早期试玩图解\\n\\n以下保留原来的机位记录，角落面板和位置提示以[当前版本](Interface.md)为准。'}
            for n,a in changes.items():lines[n-1]=a.replace('\\n','\n')
            s='\n'.join(lines)+'\n'
        elif p.name=='Walkthrough.md':
            s=s.replace('等惯性消退、稳定条满，再按 E 锁定','等指针回稳、确认提示出现，再按 E 锁定')
            s=s.replace('[按场景看实拍](Review.html)','[查看新版界面](Interface.md)　·　[早期实拍](Review.html)')
        elif p.name=='Production.md':
            s='''# 远征 · 片尾交付

当前版本为 Glide，54 秒，60 fps。6 至 9 秒的上升段重新取样了相机路径，21 秒的推进光束保留中段 B4 轿厢经过镜头的动作。最终远景中没有地球与环站之间的缆索。片尾使用项目方提供的人声。

[观看 3840 × 1620 版](Delivery/Glide/Afterlight_Glide.mp4) · [观看游戏画幅有声版](Delivery/Glide/Afterlight_60.mp4) · [复查 4.6 至 11.0 秒](Delivery/Glide/Glide_04.6-11.0.mp4) · [交付记录](Delivery/Glide/Delivery.json)

UE 使用 1920 × 816 的视频轨，原有声音由独立音轨同步播放。

## 早期 B4 交付记录

'''+s.split('\n',2)[-1].replace('## 当前交付','### B4 旧版')
        dst.parent.mkdir(parents=True,exist_ok=True)
        dst.write_bytes((s.replace('\n','\r\n')if p.name!='Production.md'else s).encode('utf8'))
        assert rel not in proposal['original']
        proposal['original'][rel]=prev;proposal['final'][rel]=digest(dst)
        docs[rel]=dst
    return docs

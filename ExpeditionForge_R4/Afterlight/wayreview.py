"""Offline comparison of the prior playable and the current package using native frames."""
from wayproof import *
import inspection as ins
import argparse
def make(tag):
    ins.OLD=PREV
    ins.LEFT='AShip'
    ins.OUT=REVIEW
    d=ins.Review(argparse.Namespace(rev=tag,run='AShip'))
    src=G/tag/'AShip'
    audit=read(src/'audit.json')
    test=audit['summary']
    assert test==dict(passed=25,failed=0,untested=0)
    def group(name):d.group(name)
    def more(run,items,other=None):
        for i,title,desc in items:
            d.extra(run,title,desc,i,other,PREV)
    group('接驳通道')
    more('ABearing',[
        (1047,'离座后 · 6 m','玩家站在舱门前。没有按 Tab，接驳通道的名称、菱形和米数已出现。'),
        (1110,'转身看向舱内','通道离开视野后，左侧箭头指出回转方向。人物仍在原地，距离保持 6 m。'),
        (1182,'重新面对通道','一转回通道，边缘箭头就变回门上的菱形。'),
        (1335,'不按 Tab','留在原地，标记没有定时淡出。'),(1471,'原地停留','从离座起已过去约 16 秒，仍然没有按过 Tab。'),
        (1493,'按住 Tab','地图独占导航位置，舱门上不再叠画第二个标记。'),
        (1511,'松开 Tab','地图收起，标记回到原来的门上。'),
        (1570,'切到第三人称','摄像机向后移动，读数按人物的位置计算。'),
        (1660,'接近舱门','走向接驳通道，距离随脚步缩短。'),
        (1685,'到达门前','通道位置没有改变，米数已降到 2 m。')],'AOldBearing')
    group('连续操作')
    v=REVIEW/'Airbridge.mp4'
    z=read(v.with_suffix('.json'))
    assert z['build']==tag and z['run']=='AReplay' and z['hash']==digest(v)
    assert read(G/tag/'ABearing'/'inputs.json')['decks']==read(G/tag/'AReplay'/'inputs.json')['decks']
    d.current.append(dict(clip=v.name,poster=d.samples[0]['after']['preview'],title='返程舱 · 连续操作',
        caption='离座、转身、停留、查地图、切换视角，再走向通道。来自独立游戏的连续静音画面。',
        label='30 fps   /   %.1f s'%(z['count']/30)))
    d.clips+=1
    group('手册与地图')
    more('APortal',[(84,'空间站操作手册','手册底部只保留框外的自由练习入口。通用控制中标明按住 Tab 查看地图与指引。'),
        (116,'关闭手册','返回现场后，目标仍在内闸上。'),
        (138,'手动精简','按 F2 进入精简模式，字幕保留。'),
        (165,'恢复常规显示','再次按 F2，现场目标恢复。')],'APortal')
    more('AControls',[(128,'原地检查','依次按过原先的六个场景快捷键，角色仍在对接廊。'),
        (247,'手册中再检查','在手册里按同一组键，仍停在本关。'),
        (299,'空间站地图','按住 Tab 查看当前位置与通道。'),(355,'继续前进','关闭地图后，目标距离继续更新。')])
    group('雪原公路')
    d.story('Road',[
        (651,'分岔口','跟随前方标记。画面上方仅短暂提示地图按键。'),
        (950,'冰面风口','驶入冰面路线，下一个路标出现在道路前方。'),
        (1351,'驾驶外景','切换到车外，距离仍从车辆的位置计算。'),
        (1742,'暗冰路段','经过上一处路标后，名称和距离一起更新。'),
        (2092,'汇合点','两条支路汇入同一段公路。'),
        (2866,'接近入口','入口标记与车速表各自负责一个读数。'),
        (3468,'进泊位','驾驶室已经接近停车线，标记仍指向前方泊位。'),
        (3521,'停稳','达到停车条件后，轮到下车提示。'),
        (3727,'步行进站','下车后标记切换到基站入口。')])
    more('AChart',[(988,'冰面路线图','在车辆移动时按住 Tab，查看所选分支与下一处地标。')])
    more('BChart',[(960,'旧运料渠','另一条路线使用自己的地标。'),(1339,'检修湾地图','沿运料渠行驶，地图标记随当前路段更新。'),(1572,'检修湾下车','临时下车后，标记指回车旁。')])
    group('基站货场')
    d.story('Breach',[(300,'货场入口','拦截目标使用暖色，同行标识用青色。'),
        (398,'交战中','中央准星和目标标签分开。'),
        (1030,'前往登舱口','战斗结束后指向电梯入口。'),
        (1200,'进入 B4','沿登舱口的标记向前。'),
        (1259,'确认登舱','进入有效区域后才出现确认操作。'),
        (1265,'进入剧情','交接开始，导航随操作一起退场。')])
    more('BBypass',[(443,'检修通道','进入侧路后，导航切换到检修端子 01。'),(521,'端子 01','靠近有效位置后出现交互键。'),
        (531,'端子 02','第一处完成后立刻切到第二处。'),(964,'离开检修通道','出通道后按当前可走的路线继续。')],'BBypass')
    group('B4 上行')
    d.story('LFT',[(66,'进入客舱','上行的座位目标是 07A。'),
        (129,'到达座位','进入座位范围后可入座。'),
        (423,'系好安全带','乘坐操作接手，不保留已经完成的座位标记。'),
        (813,'升空','观景时让出窗外画面。'),
        (2346,'到站','靠站开门后可以解带。'),
        (2503,'离开座位','接驳通道出现在客舱门外。'),
        (2583,'进入通道','名称、菱形和距离跟随通道。')])
    more('ASeatTurn',[(165,'背对座位','转身时，屏幕边缘仍指向 07A。'),(247,'转回座位','回到座位方向后再显示入座操作。')],'ASeatTurn')
    group('轨道站')
    more('ASightline',[(176,'正对内闸','标记指向门扇，通行操作在视野下方。'),
        (205,'转身离开','交互提示收起，目标名、距离和边缘方向仍然可见。'),
        (311,'转回内闸','回到可操作角度时重新提示通行。')],'ASightline')
    d.story('Orbit',[(216,'进入气闸','穿过内闸后，目标更新到气闸内部。'),
        (265,'减压','两道门互锁时看门边气压。'),
        (375,'出舱','引导点设在门外侧，避免穿过门槛后被指回舱内。'),
        (508,'站外设备','走出外闸后，根据当前任务切换目标。'),
        (2180,'救援信标','接近维护平台上的值守员。'),
        (2567,'带人返航','救援交接后，目标切换到返回外闸。'),
        (2935,'回到气闸','进入已开启的舱门后，继续向气闸内部移动。'),
        (3054,'增压','等待增压时让出通道方向。'),
        (3210,'回到站内','通过内闸后继续前往返程舱。')])
    group('返程与点火')
    d.story('Descent',[(18,'返程 08A','返程使用 08A，和上行座位区分。'),
        (65,'经过同行队员','沿座椅之间的过道走近 08A。'),
        (79,'到达入座位置','距离按入座触发位置计算。标记落在座位旁的过道，和队员及入座键错开。'),(481,'返程途中','就座后不再显示座位位置。'),(993,'到站起身','画面自动接续到下一个可前往的目标。'),(1046,'返回基站','菱形和按键上下错开，保留接驳通道的位置与距离。')])
    d.story('Return',[(21,'货运泊位','前往地面通道。'),(183,'转入检修廊','按当前通道的转角更新目标。'),(513,'走向检修门','从设备旁绕行。'),(719,'接近控制区','走近后再确认交互。')])
    d.story('Core',[(28,'控制室','最后一段指向点火操作台。'),(222,'靠近操作台','交互条件成立时才出现按键，标记留在控制台上。'),(499,'点火演出','演出开始，收起操作引导。'),(577,'点火之后','完成后接到新的目的地。'),(902,'走向尾声','最后的交接点保留到进入尾声。')])
    method=f'改前是上次发布的独立试玩版，改后是本次打包的版本。两次主线使用同一套键鼠操作，七段主线通过 {test["passed"]} 项检查。另测了转身、停留、两条雪原路线、切换视角、手册、读档和地图。'
    record=dict(revision=tag,baseline=PREV,run='AShip',worlds=sorted(d.locations),pairs=d.matched,
       observations=len(d.samples),clips=d.clips,summary=test,trace=audit['trace_sha256'],controls=audit['controls_sha256'],samples=d.samples)
    (REVIEW/'evidence.json').write_text(json.dumps(record,ensure_ascii=False,indent=1),encoding='utf8')
    layout=dict(groups=d.groups,total=f'{d.matched} 组对照  ·  {len(d.samples)} 个时刻',facts=method)
    page=(C/'review.ui.html').read_text('utf8').replace('远征 · 实机画面对照','远征 · 任务指引对照').replace('远征　实机对照','远征　任务指引')
    assert page.count('__REPORT__')==1
    (REVIEW/'index.html').write_text(page.replace('__REPORT__',json.dumps(layout,ensure_ascii=False)),encoding='utf8')
    print(REVIEW,len(d.groups),len(d.samples),'frames',d.matched,'pairs',d.clips,'clips',flush=True)
if __name__=='__main__':make(sys.argv[1])

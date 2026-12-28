"""Build the Chinese QA sheet only after the recorded final runs and direct checks have completed."""
from b4_receipt import *
def report():
    d=read(REP/'PassengerEvidence.json');runs=d['captures'];first,last=runs
    assert len(runs)==2 and first['rate']==30 and last['rate']==60
    assert first['rendered']and not last['rendered']
    for t in runs:
        m=t['markers']
        assert t['acceptance']and t['actors']==len(t['neighbour'])==1
        assert m['stages']==list(range(8)) and not m['status']and m['latch']['drift_probes']==0
        assert m['full_poses']==t['count']and m['fasten']['partial_rewind'] and len(m['lenses'])==4
        assert t['near_plane']['projections']==0 and all(z['pairs']==0 for z in t['validation'].values())
        assert t['quality']['pose_leader_mm']<.01 and t['quality']['projection_delta']<=.00001
        assert t['peak']['joints_mm']<.2 and t['peak']['joints_deg']<.35
    x,y=first['sample'],last['sample'];where=x.removeprefix('Team_')
    def ct(k):return sum(q['validation'][k]['poses']for q in runs)
    def total(k):return sum(q['markers'][k]for q in runs)
    def maxof(k):return max(q['peak'][k]for q in runs)
    def min_gap(k):return min(q['minimum_sampled_pad_to_tongue_gap'][k]['mm_min_med_max'][0]for q in runs)
    def max_gap(k):return max(q['minimum_sampled_pad_to_tongue_gap'][k]['mm_min_med_max'][2]for q in runs)
    hero=first['markers']['station2']['nearest_helmet_cm'];moves='、'.join(k for k,n in first['fingers'].items()if n==30)
    inside=total('interior_recorded');count=first['count']+last['count']
    guide=read(REP/(x+'-anchors.json'))['phases']['free']
    def xyz(k):return '、'.join(f'{a:.1f}' for a in guide['joints_cm'][k])
    rows=[]
    for label,k,target in [('双手手套','hands','两只锁舌、织带、锁合指示、卷收器、压杆、座椅、座号牌与踏板'),('头盔','front','压杆、座椅、座号牌'),('背肩护具','yoke','压杆、座椅、座号牌'),('双鞋','boots','固定踏板、座椅')]:
        a,b=first['validation'][k],last['validation'][k]
        rows.append(f"| {label} | {a['faces']:,} | {target} | {a['poses']:,} | {b['poses']:,} | 0 |")
    if all('cuff'in z['validation']for z in runs):
        a,b=first['validation']['cuff'],last['validation']['cuff']
        rows.append(f"| 腕甲与袖口 | {a['faces']:,} | 锁舌与锁合指示 | {a['poses']:,} | {b['poses']:,} | 0 |")
    views=sorted(Path(x['file']).stem for x in d['views']);special='、'.join(k for k in views if k.startswith('17b'))
    if special:special='起身补帧包括 '+special+'。'
    text=f"""# 07A 乘员验收

主工程 PolarShift_R4 的 BP_LFT_Traveller 保持单一控制权。旅客是已有 47 号 SH Arctic 的天梯装配，原 07B 邻座保留。第一人称只显示同骨架内景服，外部机位显示全身、面罩和背肩护具。全身与两件硬件在内景继续承担投影。七个原 07A 人体占位件保留蓝图作用，检查期间未观察到重复显示。

## UE 实测

| 记录 | 固定步长 | 渲染 | 角色采样 | 内景采样 | 过程 |
| --- | --- | --- | --- | --- | --- |
| {x} | 30 Hz | D3D12 | {first['count']:,} | {first['markers']['interior_recorded']:,} | 站台至离舱，八阶段、四机位 |
| {y} | 60 Hz | NullRHI | {last['count']:,} | {last['markers']['interior_recorded']:,} | 同路线，关闭画面输出 |

两次共 {count:,} 次姿势，逐次读取 70 骨、两套衣物的三个实时形变和十个关键插座。内外组件的同名插座读数一致。实际动作时间与未压缩源姿势对比，六段专用动作中的最大关节位移差为 {maxof('joints_mm'):.5f} 毫米，转角差为 {maxof('joints_deg'):.5f}°。该比较扣除了进场前 13.5% 的步态混合，并计入颈部和头部的观察转动。指标描述动画还原精度，不能替代流畅性或帧率。

专用动作每条 70 个动画轨，含 30 个指节。{moves} 各有 30 个指节相对片头变化超过 0.7°。扣带时以稳定夹持为主，主动松手会跟随原机构退回，靠站静候只保留小幅呼吸。原版站台自由行走及离座漂移沿用主工程对应动作。二号站外部仰拍镜头与头盔最近的时刻为序列 {hero[1]:.3f} 秒。

## 07A 静坐校准

坐标按 Seat_07A 局部空间取值，单位为厘米。正 X 指向乘员左侧，正 Y 朝向前方，正 Z 向上。入座后尚未拉带时，骨盆为（{xyz('pelvis')}），两肩关节间距 {guide['shoulder_joint_span_cm']:.2f}，左膝（{xyz('calf_l')}）、右膝（{xyz('calf_r')}），原相机视点高度 {guide['camera_cm'][2]:.2f}。镜头保持场景原有轨迹，不绑到外景面罩。座椅承担后倾与平移，动作根骨维持原点。扣带、锁定、飞行、等压四个阶段读取到的身体组件原点与座椅最大偏移为 {max(q['calibration']['peak_root_displacement_mm'] for q in runs):.4f} 毫米。

[静坐、锁扣和四次受载坐标](Reports/{x}-anchors.json)保留了两手、手指、锁舌与足部位置。按住与松开均通过 Harness 连续驱动同一片段。两次测试中该片段与原进度换算的时间差均低于 0.001 毫秒。

## 接触和镜头检查

| 部位 | 单帧三角面 | 核验对象 | 30 Hz 姿势 | 60 Hz 姿势 | 相交姿势 |
| --- | --- | --- | --- | --- | --- |
{chr(10).join(rows)}

双手覆盖从入座到离座的全部受测姿势，包括锁定后的自主观察、全程飞行与靠站。硬件轮廓按实际运动姿势逐次更新。另以静止姿态手腕关节 12 厘米内的前臂及相邻三角面检查袖口和腕甲，覆盖入座、扣带、锁定首秒和离座。头盔重点抽检压杆升降和二号站，背肩护具及双鞋重点抽检入座、后倾与起身。选取拇指到小指的手套顶点，逐次计算离同侧锁舌最近一点的距离，扣带左手范围 {min_gap('2L'):.2f}–{max_gap('2L'):.2f} 毫米，右手 {min_gap('2R'):.2f}–{max_gap('2R'):.2f} 毫米。该数值用于排查悬空或穿插，未模拟接触力。

原锁舌停放动画结束时存在帧率相关残余角。现已在归位时写回相对零角，{sum(q['markers']['latch']['checked_pose_count']for q in runs):,} 次可见中性位置都与座椅朝向一致。入座左脚提前抬高，修订的 Board 仅在零基帧 11–33 影响左腿八骨，其余 62 骨逐帧局部矩阵不变。内景右上臂的袖筒末端局部收边，保留 382,222 个顶点、670,464 个三角面、原权重、UV 和三个形变增量。按主工程近裁面 1.65 厘米、横纵比 16∶9，把 {first['near_plane']['count']:,} 个内景切边候选顶点投回 {inside:,} 个内景姿势，没有落入画幅的候选点。

## 对照和限制

- [机器可读记录](Reports/PassengerEvidence.json)列出九个 FBX、19 个角色资产、载入与审计输出、动作参数、三角面检查和实际静帧的 SHA-256。路径相对于上层游戏工作目录。
- [主工程画面](../../LiftIntake/Proof/Views/{where})可核对 08_Coupling、09_Latched、12_V29_36、16_Release 与 17_Stand。{special}
- [源文件修订对照](Corrections/Applied.json)记录本轮改动。[旧源副本](Corrections/Before)可用于回退当前两项修订。若要回退，同步还原整组七个源文件及对应的两个 UE 资产，不要混用新旧 Timing 和 FBX。
- 角色检查基于真实 UE 读数，离线重建源网格 LOD 0 线性蒙皮和三个形变。使用实际锁舌角度，没有补偿。测试只覆盖记录到的进场路线、机位、观察角及关键硬件采样，未穷举所有自由站位、屏幕比例、服装自接触、材质像素或相邻采样之间的连续碰撞。
- 核验入口为 b4_measure.py。对同版记录可在本目录运行 python -B -X utf8 b4_recheck.py {x} {y}，仅使用本机 Python 和独立后台 Blender。首次采集与跨关、存档、声音和性能由主工程验证流程负责。
"""
    (Q/'PassengerEvidence.zh.md').write_text(text,encoding='utf8')
    page=Q/'Passenger.zh.md'
    a=page.read_text('utf8').split('## 正式工程验收')[0].rstrip()
    a+=f"""

## 正式工程验收

{where} 与 {y.removeprefix('Team_')} 在主工程通过乘员检查，分别使用 D3D12 30 Hz 和 NullRHI 60 Hz。共读回 {count:,} 次完整 70 骨姿势，八个阶段、内景及三个外部机位均有记录。内外组件共同跟踪的十个骨位一致，没有出现重复人体或缺失邻座。{ct('hands'):,} 次双手姿势对十件机械件及周围结构检查通过，双鞋、头盔、背肩件各自的风险窗口检查通过。近裁面 1.65 厘米时 {inside:,} 次内景姿势无切边顶点落入 16∶9 画幅。正式静帧也确认起身时右下角不再露出袖筒末端。

详见[测试条件、局部校准和边界](PassengerEvidence.zh.md)、[原始数据索引](Reports/PassengerEvidence.json)、[扣带画面](../../LiftIntake/Proof/Views/{where}/08_Coupling.png)、[二号站面罩](../../LiftIntake/Proof/Views/{where}/12_V29_36.png)和[离座对照](../../LiftIntake/Proof/Views/{where}/17b_Rise_2.png)。测量范围为这两次运行及列出的接触部件，未覆盖全部可能站位和机型。
"""
    page.write_text(a,encoding='utf8')
    print(x,y,count,inside,ct('hands'),round(maxof('joints_mm'),6),round(maxof('joints_deg'),6))
if __name__=='__main__':report()

"""Stable UE VoiceCode and Reel event map. Staging lengths never replace called Wave durations."""
from cast import D,S,matrix,reels
import json,csv
roles={'VO':69,'DRIVE':100,'OPS':24,'PA':46,'CREW':76}
keys='Move Lift Cabin Orbit Guide Crew Door Ready Inside Passenger Arc Bridge Homeway BaseAlert Takeover Follow PassGate Distress LockAlert Outside WaveOne WaveTwo Heavy HeavyOpen ShieldHint ClearRescue Linked Exfil Photo Descend Course'.split()
ops={
 'Move':'重卡已在驾驶态，靠近 07 泊位且尚未停车，给 3.65 秒报站。若已跳下车则取消。',
 'BaseAlert':'驶入基站预警区、卸货前有 3.13 秒余量时播一次。Reel 21 启动后过期。',
 'Takeover':'Reel 21 结束后看见第一批增援或第一道掩体打开，强调最后一班电梯。敌人清空则跳过。',
 'Follow':'地面战结束，笨笨开始向通行门运动。玩家已经过门则跳过。',
 'PassGate':'门框灯变绿后。Lift 触发时取消未播的 PassGate。',
 'Lift':'最终梯门开启，玩家还在基站且准备登梯。跨场景时清除。',
 'Cabin':'上行舱入座或即将入座，约 0.8 秒后。花瓣近景全程留白。',
 'Orbit':'上行到站并开门，留 0.32 秒机械落位声后播。',
 'Distress':'首次进入轨道站安全区后约 0.6 秒接入。播放完毕再排 Bridge。',
 'Bridge':'Distress 结束后约 0.24 秒接续。先交代困人位置，再给舱载导航。',
 'Guide':'求救及定位两句都结束，玩家还在双闸前才提示。到达内闸后取消。',
 'LockAlert':'双闸区域、外侧仍在交火，内闸未关时。若玩家已完成操作，优先 Door。',
 'Door':'内闸闭锁、减压实际开始时。若状态已经转移，优先 Ready。',
 'Ready':'减压结束且外闸联锁已解除，提醒检查安全索。未完成时勿播。',
 'Outside':'外闸开启或玩家即将出舱，限一次。第一波已出现则跳过。',
 'WaveOne':'首批编队到达提示方位。第二波已经出现则取消。',
 'WaveTwo':'第二批敌机切入。第三阶段开始时停止排队。',
 'Heavy':'第三阶段护盾阵列亮起且能被击中的瞬间，最高优先级。避开上一批提示。',
 'ShieldHint':'护盾未破且母舰本体连续错误命中数次，Heavy 结束 2.4 秒后才可说一次。',
 'HeavyOpen':'三处阵列全部失效，反应堆确实可攻击。最高优先级，取消所有旧护盾提醒。',
 'ClearRescue':'母舰停机、交火结束。待 CoreBreak 重音约 0.85 秒过去再接地点提示。',
 'Crew':'清场但尚未连接，靠近亮灯的人时。若已经按 E 连接则跳过。',
 'Linked':'按 E 连接成功、两人都处于回程阶段。接人后避免再排 Crew。',
 'Photo':'确认安全并能看到地球木星同框，快门尚未触发，可选一次。靠近气闸时取消。',
 'Exfil':'两人开始回程且尚未关闭外闸。优先于可选拍照，不得在已增压后再播。',
 'Inside':'增压达到目标且内闸可开启才播。外闸未锁不得提前给提示。',
 'Homeway':'增压后两人均已回到内侧、即将返回电梯。不要在增压前播放。',
 'Passenger':'返回电梯、两人刚就座，约 0.25 秒后。退去电台滤波，声音在邻座。',
 'Descend':'两人都在梯内且已经下行。Passenger 播完后留 0.4 秒呼吸。',
 'Course':'进入航向校准、尚未锁定时。锁定成功或剧情结束后直接取消。',
 'Arc':'推进阵列就绪、实际达成航向锁定后。供当前流程中的校准完成确认。'}
reel_names={11:'宇宙远景落到暴雪中的重卡，司机收到电台任务',21:'卸货落地后遭突袭，调度提醒救回电梯',31:'花瓣脱离花心，留白，不播通讯',71:'起动许可、手部操作和点火喷流',72:'地球启程，音乐收尾，不播通讯'}
def code(k):return 1+keys.index(k)if k in keys else 0
def cue_gain(k,m):
    if m['reel']is not None:return None
    if k in ('Heavy','HeavyOpen'):return .534
    return .47 if m['priority']>=3 else {'PA':.406,'CREW':.445,'OPS':.437}.get(m['role'],.42)
def identify(k,m):
    m.update(voice_code=code(k),sid=roles[m['role']],asset='S_PS_Voice'+k if k in keys else 'S_PS_Reel'+str(m['reel']),condition=ops.get(k,m['trigger']),gain=cue_gain(k,m))
    return m
def generate():
    f=D/'Dialogue.json'
    records=json.loads(f.read_text('utf8'))
    assert all(k in records and k in ops for k in keys)
    assert [k for k,r in records.items() if r['reel']is None]==keys
    staging=D/'Tests/Voice/Dialogue.json'
    estimates=json.loads(staging.read_text('utf8'))if staging.exists()else {}
    for k,r in records.items():
        identify(k,r)
        if r['ready']:r['estimated_seconds']=r['seconds']
        elif estimates.get(k,{}).get('ready'):r['estimated_seconds']=estimates[k]['seconds']
        else:r['estimated_seconds']=r['max_seconds']
    tmp=D/'Temp/Cues.tmp'
    tmp.write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n','utf8')
    tmp.replace(f)
    chapters={}
    for label,(start,lenf,n) in reels.items():
        lines=[]
        for k,r in records.items():
            if r['reel']==label:
                a,b=r['sync']
                end=min(b,a+r['seconds'])
                lines.append(dict(key=k,speaker=r['speaker'],sid=r['sid'],text=r['text'],start=a,end=round(end,6),deadline=b))
        chapters[label]=dict(id=label,asset=f'S_PS_Reel{label}',scene=f'{label//10:02d}',trigger=reel_names[label],
           seconds=n,film_start_frame=start,film_frames=lenf,film_rate=24,lines=lines)
    table=dict(keys=keys,voice_code={k:code(k)for k in keys},radio=[records[k]for k in keys],reels=chapters)
    (D/'Schedule.json').write_text(json.dumps(table,ensure_ascii=False,indent=2)+'\n','utf8')
    with (D/'Schedule.csv').open('w',encoding='utf-8-sig',newline='')as stream:
        w=csv.writer(stream);w.writerow(['类型','编号','调用键','章节','说话人','秒数','预留秒数','片内开始秒','优先级','音量','台词','调度条件','已定稿'])
        for k in keys:
            r=records[k]
            w.writerow(['电台',code(k),k,r['scene'],r['speaker'],r['estimated_seconds'],r['max_seconds'],'',r['priority'],r['gain'],r['text'],r['condition'],r['ready']])
        for codeid,c in chapters.items():
            w.writerow(['过场',codeid,'Reel'+str(codeid),c['scene'],'',c['seconds'],c['seconds'],'','','','',c['trigger'],(S/(c['asset']+'.wav')).exists()and(D/'Index/Delivered'/('Reel'+str(codeid)+'.json')).exists()])
            for r in c['lines']:w.writerow(['片内台词',codeid,r['key'],c['scene'],r['speaker'],round(r['end']-r['start'],4),round(r['deadline']-r['start'],4),r['start'],'','',r['text'],'已含在整段混录中，不另触发。',records[r['key']]['ready']])
    print(len(keys),'radio',len(chapters),'reels')
if __name__=='__main__':generate()

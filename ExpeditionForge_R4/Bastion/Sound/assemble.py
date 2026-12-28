"""Rebuild the import manifests, cross-check every active source against the team's recorded provenance."""
from carrier import *
from collections import defaultdict
def build():
    active=[];radio=[];index=defaultdict(set);layers=[];proof=[]
    prev=load_json(HOME/'SoundBank.json')
    with (HOME/'Credits.csv').open(encoding='utf-8-sig')as f:
        existing={q[1]:q for q in list(csv.reader(f))[1:]}
    for file in sorted(NOTES.glob('*.json')):
        row=load_json(file);frags=row.pop('fragments')
        out=(ROOT/'Radio' if row['group']=='radio' else WAV)/row['file']
        assert out.is_file() and row['sha256']==hexsum(out),str(out)
        assert row['name']==row['file'].split('.')[0] and row['name']==PREFIX+row['key']
        if row['group']=='radio':radio.append(row)
        else:active.append(row)
        for src,spans in frags.items():
            assert src in legal and legal[src][3]=='CC0'
            index[src].add(row['key'])
            for raw_a,dur,rate,rev in spans:
                layers.append([row['key'],src,raw_a,dur,rate,rev])
    assert len(active)==20
    assert {f.name for f in WAV.glob('*.wav')}=={m['file']for m in active}
    assert {m['key']for m in active if m['loop']}=={'ServoBed','FriendBed','HostileBed'}
    assert {m['key']for m in active if m['channels']==1}=={'Friend1','Friend2','Hostile1','Hostile2'}
    alt=load_json(ROOT/'Alternates/01/Heavy.json')
    for path in alt['fragments']:index[path].add('Alternate01/Heavy')
    assert alt['sha256']==hexsum(ROOT/'Alternates/01'/alt['file'])
    # The previews reuse only original R4 mixdown tracks, recorded provenance below.
    for f in DEMOS.glob('*.json'):
        preview=load_json(f)
        assert hexsum(DEMOS/preview['file'])==preview['hash']
        for k in preview['keys']:
            if not k.startswith('!'):continue
            wave=prev[k[1:]]
            assert hexsum(ASSETS/wave['file'])==wave['sha256']
            proof.append(dict(file=wave['file'],sha256=wave['sha256'],preview=preview['name'],sources=wave['sources']))
            for source in wave['sources']:
                if source in existing:index[source].add('Preview/'+k)
    for m in radio:
        index['Takes/VD/D01.wav'].add(m['key'])
    notices=[]
    for path in sorted(index):
        e=existing[path]
        assert hexsum(HOME/path)==e[5],path
        notices.append([e[0],path,e[2],e[3],e[4],e[5],e[6],', '.join(sorted(index[path])),e[8]])
    for loaded in sorted((ROOT/'Takes').glob('*.json')):
        m=load_json(loaded)
        assert hexsum(loaded.with_suffix('.wav'))==m['sha256']
        q=existing['Takes/Ops2/HeavyOpenA.wav']
        used_by=[a['key']for a in radio if a.get('take')==m['key']]
        notices.append(['项目合成备选','Bastion/Sound/Takes/'+loaded.stem+'.wav',
            q[2],q[3],q[4],m['sha256'],q[6],', '.join(used_by)or'备选',q[8]])
    table(ROOT/'Licenses.csv',['类别','素材路径','作者','许可或模型许可','既有来源记录','SHA-256','原页面摘要或模型版本',
        '引用项','备注'],notices)
    table(ROOT/'Layers.csv',['cue','source','source_start','result_duration','rate','reversed'],layers)
    table(ROOT/'Timing.csv',['调用名','分组','时钟原点','延时秒','时长秒','循环','声道','基础增益','电台中系数','电台中增益','优先级','动作','描述','互斥或增益'],
       [[r['name'],r['group'],r.get('anchor'),r.get('offset'),r['seconds'],r['loop'],r['channels'],r['gain'],r['voice_scale'],
        round(r['gain']*r['voice_scale'],4),r['priority'],r['trigger'],r['description'],r['note']] for r in active+radio])
    store_json(ROOT/'Cues.json',active)
    store_json(ROOT/'RadioCues.json',radio)
    store_json(ROOT/'PreviewInputs.json',proof)
    print(len(active),'game cues,',len(radio),'radio options,',len(notices),'source records,',len(layers),'licensed slices')
if __name__=='__main__':build()


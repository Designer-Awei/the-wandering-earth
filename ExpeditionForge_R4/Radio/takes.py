"""Local synthetic dispatch and driver presets. Text-only. No voice references."""
from pathlib import Path
import sys,json,time,os,hashlib,threading
sys.dont_write_bytecode=True
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1',TOKENIZERS_PARALLELISM='false')
R=Path(__file__).resolve().parent
lab=R.parents[2]/'ExpeditionForge_R4/SoundLab'
sys.path.insert(0,str(lab))
from voice_direct import free_mem
import soundfile as sf
import numpy as np
out=R/'Takes'
out.mkdir(exist_ok=True)
def monitor():
    while True:
        time.sleep(.52)
        if free_mem()<3.6:
            print('Yielding CPU memory for UE.',flush=True)
            os._exit(39)
ops='普通话，年轻的女调度员，声音清亮，咬字干净。贴近话筒跟一个熟悉的同事直接说话，语气自然。'
talent=[
 ('Driver','Ryan','电源就位！','用标准普通话喊出话来。正在卸一件很重的箱子，短促有力，最后一个字喊出来。',152468320),
 ('DriverB','Ryan','电源就位！','普通话，中国男青年，语气急迫，刚确认卸货完毕，向同事汇报情况，声音坚定有力。',31663),
 ('HaulIn','Vivian','最后一班电梯断电了，把应急电源送到零七号泊位！',ops+'十万火急，情况紧张，气息短促，语速偏快，着重提醒对方注意最后的泊位编号。',118810684),
 ('Restored','Eric','电源就位！', '普通话，青年男声，正在工作，带点喘气，语气利落自然。刚确认接通电源，干脆地向队友大声汇报。',81065),
 ('HaulOut','Vivian','供电恢复。基站遇袭！快进货道！',ops+'刚松了一口气，突然受到惊吓，迅速大声喊，后两句很急迫，清晰又有力量。',921761),
 ('HaulWarn','Vivian','基站遇袭！快进货道！',ops+'万分危急，气喘吁吁，努力提高音量，高声急切地向同伴求助。',1721),
 ('PowerOn','Eric','供电恢复！', '普通话，青年男声，正在工作，带着喘息，语气利落自然。刚确认电源恢复，大声向同伴汇报。',55334),
 ('HaulInB','Vivian','最后一班电梯断电了！把应急电源送到零七号泊位！',ops+'仓促且坚定地命令队友，快，赶路！报清楚地点，喘一口气，接着说。',311688),
]
def run(keys):
    queue=[p for p in talent if (not keys or p[0] in keys) and not (out/(p[0]+'.json')).exists()]
    if not queue:return
    print('RAM',round(free_mem(),1),flush=True)
    if keys:queue.sort(key=lambda r:keys.index(r[0]))
    limit=time.monotonic()+70.
    while free_mem()<11.6 and time.monotonic()<limit:time.sleep(1.)
    if free_mem()<11.6:raise RuntimeError('Insufficient CPU memory')
    threading.Thread(target=monitor,daemon=True).start()
    import torch
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(4);torch.set_num_interop_threads(1)
    m=Qwen3TTSModel.from_pretrained(str(lab/'Checkpoint/QwenCV'),device_map='cpu',dtype=torch.float32,attn_implementation='sdpa',local_files_only=True)
    m.model.eval()
    for name,voice,text,instruction,seed in queue:
        kwargs=dict(text=text,language='Chinese',speaker=voice,instruct=instruction,do_sample=True,
                    repetition_penalty=1.05,temperature=.83,top_k=48,top_p=.97,
                    subtalker_temperature=.84,max_new_tokens=106,non_streaming_mode=True)
        print('START',name,text,free_mem(),flush=True)
        torch.manual_seed(seed)
        with torch.inference_mode():waves,sr=m.generate_custom_voice(**kwargs)
        x=np.asarray(waves[0]).reshape(-1)
        assert x.size and np.isfinite(x).all() and sr==24000
        f=out/(name+'.wav')
        sf.write(f,x,sr,subtype='FLOAT')
        meta=dict(model='QwenCV',seed=seed,args=kwargs,frames=len(x),rate=sr,seconds=len(x)/sr,sha256=hashlib.sha256(f.read_bytes()).hexdigest())
        f.with_suffix('.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),'utf8')
        print('DONE',name,len(x)/sr,round(free_mem(),1),flush=True)
if __name__=='__main__':run(sys.argv[1:])

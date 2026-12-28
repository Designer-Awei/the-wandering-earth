"""Isolated render inspection. The mixer runs on game steps and writes the
master submix. No microphones, loopback capture, audio playback or game-state edits.
"""
from core import *
import re
class Take:
    def __init__(self,r):
        self.r=r
        self.key='Dome_'+re.sub('[^a-zA-Z0-9_]','_',TAG)
        self.out=B/'Checks'/'Frames'/self.key; self.out.mkdir(parents=True,exist_ok=True)
        self.image=GPU and os.environ.get('R4_VIDEO')=='1'
        self.audio=os.environ.get('R4_SOUND_MIX')=='1'
        self.last=None
        self.start=time.monotonic()
        self.n=0;self.done=False
        self.log=[]
        self.ack=dict(events=self.log,video=self.image,audio=self.audio,root=str(self.out))
        r.doc.update(inspection=self.ack)
        if GPU:u.SystemLibrary.execute_console_command(r.world,'DisableAllScreenMessages',r.pc)
        if self.audio:
            self.bus=u.AudioMixerLibrary
            mode=str(self.bus.get_audio_device_render_mode(r.world))
            self.ack.update(mode=mode,soundPath=str(E/'Saved/BouncedWavFiles/R4'/ (self.key+'.wav')))
            assert 'DETERMINISTIC' in mode.upper(),mode
            self.bus.start_recording_output(r.world,162.)
        self.n0=time.monotonic()
    def next(self,n,t):
        r=self.r
        def v(k):
            try:return get(r.pawn,k)
            except Exception:
                if k=='ReliefScore':return -1
                raise
        state=[v(k)for k in ('Checkpoint','InCut','CutID','VoiceCode','RaidWave','OfflineCount','Dings','ShieldLoss','ReliefScore','Rescued','QuietZone','PhotoBusy')]
        if state!=self.last:
            self.log.append([n,round(t,4),*state]);self.last=state
        if n==7:self.ack['viewPixels']=list(r.pc.get_viewport_size())
        if self.image:
            target=self.out/('%06d.png'%n)
            u.SystemLibrary.execute_console_command(r.world,'Shot -nosuffix filename="'+target.as_posix()+'"',r.pc)
        self.n=n+1
    def end(self):
        if self.done:return
        self.done=True
        self.ack.update(ticks=self.n,seconds=self.n/HZ,elapsed_s=time.monotonic()-self.n0)
        if self.audio:
            self.since=time.monotonic()
            self.bus.stop_recording_output(self.r.world,u.AudioRecordingExportType.WAV_FILE,self.key,'R4')
    def settled(self):
        if not self.audio or not self.done:return True
        path=Path(self.ack['soundPath'])
        assert time.monotonic()-self.since<39.,str(path)
        try:
            with path.open('rb') as stream:
                hdr=stream.read(44)
        except (FileNotFoundError,PermissionError):return False
        if len(hdr)<44 or int.from_bytes(hdr[4:8],'little')+8!=path.stat().st_size:return False
        assert hdr[:4]==b'RIFF' and hdr[8:12]==b'WAVE' and hdr[36:40]==b'data',hdr
        chans=int.from_bytes(hdr[22:24],'little')
        rate=int.from_bytes(hdr[24:28],'little')
        size=int.from_bytes(hdr[32:34],'little')
        dur=int.from_bytes(hdr[40:44],'little')/size/rate
        self.ack.update(mixChannels=chans,mixRate=rate,mixDuration=dur)
        return True


"""Ray traced hemispheres, metric paint coordinates and corner loss masks."""
from palette import *
pin(2);deps()
import numpy as np
import stand_bake as sb
sb.C=TMP;sb.D=OUT
def bake(keys):
    info=read(LOG/'SurfaceBake.json') if (LOG/'SurfaceBake.json').exists() else {}
    for key in keys:
        if key=='BGGloves':continue
        raw=TMP/(key+'.npz')
        x=dict(np.load(raw))
        # Occlusion rays respect adjacent brackets within each rigid part.
        # Never freeze a shadow from the heels, barrel or actuator in a contact pose.
        scene=sb.EmbreeScene();geom=sb.TriangleMesh(scene,x['v'],x['t'])
        rays={'BGCockpit':72,'BGSlide':52,'BGPitch':48,'BGReady':36,'BGFoot':36,'BGYaw':40,'BGCell':48,'BGNeedle':72,'BGHandles':72}
        r=sb.bake(0,x,scene,rays[key])
        with np.load(TMP/'packed0.npz')as q:
            t=q['t'];pos=q['v'][t];n=q['n'];uv=q['uv'];uc=q['uc'].reshape(-1,3,2)
        norm=sb.unit(np.cross(pos[:,1]-pos[:,0],pos[:,2]-pos[:,0]))
        # Main enamel repeats every 1.74 m. Switch to 52 cm at the controls.
        uv*=1./.587/(.524 if key in ('BGCockpit','BGReady','BGNeedle','BGHandles')else 1.74)
        # Translate by integer repeats close to the origin per face. Invariant
        # with wrapping. Sub-millimetre corners retain precision even at +12 m.
        uv-=np.floor(uv.mean(1))[:,None,:]
        # Deterministic per-alloy microstructure offsets.
        swatch=x['m'][:,None]
        uv+=(np.stack((swatch*.4211,swatch*.7659),axis=-1)%1.).astype('f')
        q16=uv.astype('e').astype('f');a=q16[:,1]-q16[:,0];b=q16[:,2]-q16[:,0]
        collapsed=abs(a[:,0]*b[:,1]-b[:,0]*a[:,1])<1.2e-8
        # Rebase only FP16-degenerate bevel fragments near UV 0; preserve
        # their tangent orientation and density wherever the format permits.
        uv[collapsed]-=np.round(uv[collapsed].mean(1))[:,None,:]
        q16=uv.astype('e').astype('f');a=q16[:,1]-q16[:,0];b=q16[:,2]-q16[:,0]
        flat=abs(a[:,0]*b[:,1]-b[:,0]*a[:,1])<5.e-9
        uv[flat]=uv[flat].mean(1)[:,None,:]+np.array([[-.00071,0.],[.00071,0.],[0.,.00142]],'f')[None]
        uv[x['decals']]=x['mapping']
        # Prefer projections rebased in a neighbouring tile that preserve
        # the area sign and positive tangent frame on broad enamel faces.
        curve=np.clip(1.-(n*norm[:,None,:]).sum(-1),0.,1.)
        wear=np.zeros(len(x['v']),'f')
        np.maximum.at(wear,t.ravel(),curve.ravel())
        allow=np.array([.033 if k in ('void','rubber','glass','cloth','pad','shade','led','marker','pearl','ruby')else .39 if k in ('carbon','iron','steel','bright','cast')else .94 for k in P],'f')
        loss=np.clip((np.sqrt(wear[t]*1.61)-.115)*1.24,0.,1.)*(.17+.83*uc[:,:,1])*allow[x['m']][:,None]
        w=np.stack((loss,np.clip(uc[:,:,1],.01,.999)),-1).astype('f')
        dest=TMP/('AO_'+key+'.npz')
        np.savez(dest,uv=uv.astype('f'),uc=uc,wear=w,n=n)
        r.update(raw=sha(raw),low_precision_repairs=int(sum(flat)),edge_mean=float(loss.mean()),bake=sha(dest))
        info[key]=r
        save(LOG/'SurfaceBake.json',info)
        print(key,'mean wear',round(float(loss.mean()),4),'uv rescue',sum(flat),flush=True)
if __name__=='__main__':bake(sys.argv[1:]or list(ref.MESHES))

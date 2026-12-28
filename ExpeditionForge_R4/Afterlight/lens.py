"""Offline HDR renderer. Raster PBR / two shadow frusta / volumetric integration / film response.
All transforms are recalculated in 3D at every temporal sample, including wheel motion.
"""
from cast import *
import moderngl as gl
from PIL import Image
import time,os,sys
def glsl(key):
    src=(ROOT/key).read_text('utf8')
    src=src.replace('// @common', (ROOT/'shared.glsl').read_text('utf8'))
    if '// @snow'in src:src=src.replace('// @snow',(ROOT/'snow.glsl').read_text('utf8'))
    return src.replace('// @world',(ROOT/'world.glsl').read_text('utf8')) if '// @world' in src else src
def put(program,name,value):
    if name not in program:return
    u=program[name]
    if isinstance(value,np.ndarray)and value.ndim==2:u.write(np.ascontiguousarray(value.T,dtype='f4').tobytes())
    elif isinstance(value,(list,tuple,np.ndarray)):u.value=tuple(float(i)for i in value)
    elif isinstance(value,(np.floating,float)):u.value=float(value)
    else:u.value=value
def tex(program,name,resource,slot):
    if name not in program:return
    resource.use(slot);program[name].value=slot
def hashvolume():
    path=CACHE/'mist128.bin'
    if not path.exists():
        from scipy.ndimage import map_coordinates
        rng=np.random.default_rng(70271)
        sz=128
        g=np.indices((sz,sz,sz),np.float32)
        tex=[]
        for f in (8,16,32,64):
            t=map_coordinates(rng.standard_normal((f,f,f)).astype('f4'),g*(f/sz),order=3,mode='grid-wrap')
            tex.append(np.clip(np.rint(127.5+46.*t),0,255).astype('u1'))
        np.stack(tex,-1).tofile(path)
    return path.read_bytes()
FULLVERT="""#version 450
out vec2 uv;
void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0,1);}"""
GEO="""#version 450
uniform mat4 model;
uniform mat4 vp;
in vec3 pos;
in vec3 nor;
in vec2 st;
in float idx;
out vec3 wp;out vec3 wn;out vec3 local;
out vec2 coord;flat out int matid;
void main(){
wp=(model*vec4(pos,1.)).xyz;wn=mat3(model)*nor;local=pos;coord=st;matid=int(idx+.5);
gl_Position=vp*vec4(wp,1.);
}"""
DEPTH="""#version 450
in vec3 pos;uniform mat4 model;uniform mat4 vp;
void main(){gl_Position=vp*model*vec4(pos,1.);}"""
class Object:
    def __init__(self,r,mesh,matrix,shadow=True):
        vv,ii=mesh;c=r.ctx
        self.model=matrix;self.shadow=shadow;self.count=len(ii)
        self.vbo=c.buffer(np.ascontiguousarray(vv,dtype='f4').tobytes())
        self.ibo=c.buffer(np.ascontiguousarray(ii,dtype='u4').tobytes())
        attribs=('3f 3f 2f 1f','pos','nor','st','idx')if 'st'in r.surface else ('3f 3f 8x 1f','pos','nor','idx')
        self.mesh=c.vertex_array(r.surface,[(self.vbo,*attribs)],index_buffer=self.ibo)
        self.depth=c.vertex_array(r.sunprog,[(self.vbo,'3f 24x','pos')],index_buffer=self.ibo)
    def release(self):
        for o in [self.mesh,self.depth,self.vbo,self.ibo]:o.release()
class Renderer:
    def __init__(self,w,h,quality=0,mode='engine'):
        self.w=w;self.h=h;self.ar=w/h;self.quality=quality;self.mode=mode
        self.ctx=c=gl.create_standalone_context(require=450)
        self.pal=Palette();self.objects=[];self.globals={};self.bitmaps={}
        print('Afterlight',w,h,c.info['GL_RENDERER'],mode,flush=True)
        self.surface=c.program(vertex_shader=GEO,fragment_shader=glsl('steel.glsl'))
        self.sunprog=c.program(vertex_shader=DEPTH,fragment_shader='#version 450\nvoid main(){}')
        self.quads={}
        for name in ('spatial','scatter','down','print','blend'):
            p=c.program(vertex_shader=FULLVERT,fragment_shader=glsl(name+'.glsl'))
            self.quads[name]=(p,c.vertex_array(p,[]))
        self.depth=c.depth_texture((w,h))
        self.depth.compare_func=''
        self.depth.filter=gl.NEAREST,gl.NEAREST
        self.depth.repeat_x=self.depth.repeat_y=False
        self.color=self.target(w,h)
        self.aux=self.target(w,h)
        self.geometry=c.framebuffer([self.color,self.aux],depth_attachment=self.depth)
        self.spatial=self.solo(w,h)
        self.atmos=self.solo(w,h)
        self.accum=self.solo(w,h,kind='f4')
        self.final=self.solo(w,h,kind='f1')
        self.bloom=[self.solo(max(1,w//(2**k)),max(1,h//(2**k)))for k in range(1,8)]
        self.fartex=[];self.lightbuf=[]
        self.matrices=[np.eye(4),np.eye(4)]
        self.mapSize=4096 if quality>=1 else 2048
        for k in range(2):
            d=c.depth_texture((self.mapSize,self.mapSize)); d.compare_func='<='
            d.repeat_x=d.repeat_y=False;d.filter=gl.LINEAR,gl.LINEAR
            self.fartex.append(d);self.lightbuf.append(c.framebuffer(depth_attachment=d))
        self.noise=c.texture3d((128,128,128),4,hashvolume(),alignment=1);self.noise.build_mipmaps()
        self.noise.filter=gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR
        self.texture('paintTex',TEX/'T_PH_Patina_Color.jpg',2048)
        self.texture('gritTex',TEX/'T_PH_Grit_Color.jpg',2048)
        self.texture('powderTex',TEX/'T_PH_Powder_Color.jpg',2048)
        self.texture('steelTex',TEX/'T_SH_Panel.png',2048)
        self.lut=None
    def texture(self,key,file,maxsize=8192,mono=False):
        with Image.open(file)as img:
            if max(img.size)>maxsize:img.thumbnail((maxsize,maxsize),Image.Resampling.LANCZOS)
            img=img.convert('L'if mono else 'RGB')
            tex0=self.ctx.texture(img.size,1 if mono else 3,img.tobytes(),alignment=1)
            tex0.build_mipmaps();tex0.filter=gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR;tex0.anisotropy=6.
            self.bitmaps[key]=tex0
    def target(self,w,h,kind='f2'):
        t=self.ctx.texture((w,h),4,dtype=kind);t.filter=(gl.LINEAR,gl.LINEAR)
        t.repeat_x=t.repeat_y=False
        return t
    def solo(self,w,h,kind='f2'):return self.ctx.framebuffer([self.target(w,h,kind)])
    def add(self,data,model=None,shadow=True):
        o=Object(self,data,np.eye(4)if model is None else model,shadow)
        self.objects.append(o)
        return o
    def sky(self):
        doc=self.pal.tex()
        self.lut=self.ctx.texture((doc.shape[1],2),4,doc.tobytes(),dtype='f4')
        print('Triangles',sum(o.count for o in self.objects),'models',len(self.objects),'colours',doc.shape[1],flush=True)
    def matrixlight(self,which,aim,span,reach=None):
        if span<.1:return
        if reach is None:reach=span*2.85
        d=unit(self.globals['sun'])
        c=Lens(v(aim)+d*reach,aim,60.,near=.1,far=reach*2.)
        self.matrices[which]=c.shadow(span)
        self.globals['sh'+str(which)]=self.matrices[which]
        self.globals['scale'+str(which)]=span
        buf=self.lightbuf[which]
        buf.use();buf.clear(depth=1)
        self.ctx.enable_only(gl.DEPTH_TEST)
        put(self.sunprog,'vp',self.matrices[which])
        for obj in self.objects:
            if not obj.shadow:continue
            if isinstance(obj.shadow,tuple)and which not in obj.shadow:continue
            put(self.sunprog,'model',obj.model)
            obj.depth.render()
        self.ctx.disable(gl.DEPTH_TEST)
    def quad(self,name,fb,arguments=None,inputs=None,additive=False):
        prog,vao=self.quads[name]
        fb.use()
        if additive:
            self.ctx.enable_only(gl.BLEND);self.ctx.blend_func=gl.ONE,gl.ONE
        else:self.ctx.enable_only(gl.NOTHING)
        for k,a in self.globals.items():put(prog,k,a)
        for k,a in (arguments or {}).items():put(prog,k,a)
        for index,(k,t)in enumerate((inputs or {}).items()):tex(prog,k,t,index)
        vao.render(vertices=3)
        if additive:self.ctx.disable(gl.BLEND)
    def expose(self,cam,t,jitter,inv_samples):
        w,h=self.w,self.h;p=self.surface;c=self.ctx
        g=self.globals
        g.update(eye=cam.eye,fw=cam.forward,ux=cam.right,uy=cam.up,sz=(w,h),jitter=jitter,aspect=self.ar,
              F=float(cam.tangent),nclip=float(cam.near),fclip=float(cam.far),clock=float(t),quality=int(self.quality),
              focus=float(cam.focus),iris=float(cam.iris),scene={'ice':0,'engine':1,'orbit':2}[self.mode])
        c.enable_only(gl.DEPTH_TEST)
        self.geometry.use();self.geometry.clear(0.,0.,0.,0.,depth=1)
        for k,a in g.items():put(p,k,a)
        put(p,'vp',cam.vp(self.ar,jitter))
        tex(p,'materials',self.lut,0)
        tex(p,'bc0',self.fartex[0],1);tex(p,'bc1',self.fartex[1],2)
        tex(p,'field',self.noise,3)
        for i,(key,value)in enumerate(self.bitmaps.items()):tex(p,key,value,i+4)
        for obj in self.objects:
            put(p,'model',obj.model)
            obj.mesh.render()
        self.quad('spatial',self.spatial,inputs={'capture':self.color,'depth':self.depth,'geo':self.aux})
        captures={'capture':self.spatial.color_attachments[0],'depth':self.depth,'field':self.noise}
        captures.update(self.bitmaps)
        self.quad('scatter',self.atmos,inputs=captures)
        if hasattr(self,'particles'):self.particles(cam,t)
        self.quad('blend',self.accum,{'weight':float(inv_samples)},{'imageIn':self.atmos.color_attachments[0]},True)
    def develop(self,t):
        base=self.accum.color_attachments[0]
        for j,fb in enumerate(self.bloom):
            self.quad('down',fb,{'level':j},{'imageIn':base})
            base=fb.color_attachments[0]
        args={'mainImg':self.accum.color_attachments[0],**{'g'+str(i):v.color_attachments[0]for i,v in enumerate(self.bloom)}}
        if 'typeface'in self.bitmaps:args['typeface']=self.bitmaps['typeface']
        self.quad('print',self.final,{'clock':float(t)},args)
        return Image.frombytes('RGB',(self.w,self.h),self.final.read(components=3,alignment=1)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    def render(self,layout,t,samples=1,shutter=.46):
        self.accum.clear(0.,0.,0.,0.)
        for j in range(samples):
            frame=t+((j+.5)/samples-.5)*shutter/24.
            jitter=(0.,0.) if samples==1 else (((j*.754877666+.5)%1.-.5)*2/self.w,((j*.569840296+.5)%1.-.5)*2/self.h)
            cam=layout.animate(frame)
            self.expose(cam,frame,jitter,1./samples)
        return self.develop(t)

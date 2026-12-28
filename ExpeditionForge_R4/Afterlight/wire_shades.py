"""Optics for the B4 insert. Keep the exposed first version of the film byte reproducible."""
from pathlib import Path
import lens
DIR=Path(__file__).resolve().parent
source=lens.glsl
def read(key):return (DIR/key).read_text(encoding='utf8')
def replace(x,key,v):
    assert key in x,key
    return x.replace(key,v,1)
def code(k):
    s=source(k)
    if k=='steel.glsl':
        s=replace(s,'float coat=texture(steelTex,xy*.1031).r;', 'float coat=texture(gritTex,xy*.1361).r;')
        s=replace(s,'float film=(scrape.g-.5)*.37+(dust.r-.5)*.322+(coat-.37)*.23+(low-.5)*.248;', 'float film=(scrape.g-.5)*.514+(dust.r-.5)*.416+(coat-.37)*.338+(low-.5)*.362;')
        s=replace(s,'vec3(.661,.851,1.073)','vec3(.737,.846,.985)')
        s=replace(s,'uniform sampler2D serialTex;', 'uniform sampler2D serialTex;\nuniform sampler2D seals;\nuniform int decal,coil,runner;uniform float through,ascent,drive;')
        s=replace(s,'if(scene==2&&matid==17)',r'''
        if(matid==decal){
            vec4 mark=texture(seals,vec2(coord.x,1.-coord.y));
            if(mark.a<.3)discard;
            albedo=pow(mark.rgb,vec3(2.08))*(.915+.611*film);
            rough=.51;metal=.137;
        }
        if(matid==coil){
            float hot=gauss(fract(local.z*.10551)*1.1);
            emission*=.226+hot*through*3.1;
        }
        if(matid==runner){
            float u=fract((local.z+ascent)*.0141);
            emission+=vec3(.21,.74,1.07)*gauss((u-.61)*19.);
        }
        if(scene==2&&matid==17)''')
        s=replace(s,'solid=vec4(max(vec3(.00005),c+emission),1.);',r'''
        float y0=abs(abs(wp.y)-12.34);
        float dx=abs(abs(wp.x+.68)-4.23);
        float dh=length(vec3(.37*dx,.21*y0,.162*(wp.z+2.)));
        float flash=.6+.4*gauss(sin(31.57*clock)*2.);
        c+=albedo*vec3(1.31,.671,.24)*drive*flash*exp(-1.3*dh)*sat(dot(n,normalize(vec3(0.,0.,-3.)-wp)));
        c+=through*albedo*vec3(.127,.337,.569)*(.54+.46*n.z);
        c+=albedo*vec3(.151,.177,.214)*(.61+.39*sat(dot(n,vec3(-1.,.01,.01))))*(1.-smoothstep(17.,61.,length(wp)));
        if(abs(wp.x+.68)<7.66 && abs(wp.y)<14.5 && abs(wp.z)<8.){
            vec3 natural=mix(vec3(.93,.884,.864),vec3(1.05,1.026,1.027),smoothstep(-3.,5.,wp.z));
            float scratch=texture(gritTex,xy*2.43).x;
            float fog=.4+.27*dust.r+.194*scrape.r+.16*speck;
            float scuff=smoothstep(.497,.769,scratch*.43+scrape.g*.31+low*.27);
            float flow=texture(paintTex,xy*vec2(.533,.061)).r;
            float d=.24*scuff+.22*flow;
            float streak=texture(paintTex,vec2((local.y+local.x*.34)*.543,local.z*.049)).g;
            float deposits=(.5-streak)*.434+(.54-low)*.113;
            float path=smoothstep(.16,1.,max(0.,1.-abs(local.y)*.070));
            float rim=1.-smoothstep(.0,.17,abs(local.z-3.71));
            c*=natural*(1.056-.79*d+.16*(.77-fog)-deposits*(.53+.47*path)-.126*rim);
            c=mix(c,c*vec3(1.5,.98,.716),.156*scuff*flow);
        }
        c*=1.-.18*through;
        solid=vec4(max(vec3(.00005),c+emission),1.);''')
    if k=='scatter.glsl':
        s=replace(s,'float t=smoothstep(22.,33.,clock);','float t=smoothstep(32.,43.,clock);')
        s=replace(s,'vec2 surface=sphereHit(planetEye,dir,R);','vec2 surface=sphereHit(planetEye,dir,R); if(surface.x<0.) surface=vec2(1.e9,-1.e9);')
        s=replace(s,'void main(){',read('wire_air.glsl')+'\nvoid main(){')
        s=replace(s,'color=vec4(c+vec3(2.26,3.04,4.1)*flare,1.);',r'''
        c=throughAir(c,dir,d,z);
        color=vec4(c+vec3(2.26,3.04,4.1)*flare,1.);''')
    if k=='plumes.frag':
        s=replace(s,'out vec4 color;','out vec4 color;\nuniform sampler2D zRail;\nuniform vec2 sz;uniform float remote;')
        s=replace(s,'color=vec4(c,0.);','if(texelFetch(zRail,ivec2(gl_FragCoord.xy),0).r<.999999)discard; color=vec4(c*remote,0.);')
    if k=='spatial.glsl':
        s=replace(s,'scene==0 && iris>.0001','scene==2 && iris>.0001')
    if k=='print.glsl':
        s=replace(s,'(1.-smoothstep(30.5,34.,clock))','(1.-smoothstep(40.5,44.,clock))')
        s=replace(s,'smoothstep(22.,23.81,clock)','smoothstep(32.,33.81,clock)')
    return s
def camera(w,quality):
    old=lens.glsl
    try:
        lens.glsl=code
        r=lens.Renderer(w,2*round(w*27/128),quality,'orbit')
    finally:lens.glsl=old
    return r

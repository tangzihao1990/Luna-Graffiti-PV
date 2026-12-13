"""GPU compositing and graphics. All screen coordinates are in units of composition height."""
import os,sys,math,subprocess,time
from pathlib import Path
os.chdir(Path(__file__).parent)
Path("work").mkdir(exist_ok=True)
Path("output").mkdir(exist_ok=True)
sys.path.insert(0,'.deps')
from math import sin,cos,exp,pi,atan2,sqrt
from PIL import Image,ImageFont,ImageDraw
import numpy as np
import moderngl as gl
import imageio_ffmpeg
FF=imageio_ffmpeg.get_ffmpeg_exe()
FPS=30
combat='--original' not in sys.argv
W,H=(1920,1080) if '--draft' not in sys.argv else (960,540)
R=16/9
X=R/2
ctx=gl.create_standalone_context()
print(ctx.info['GL_RENDERER'],flush=True)
vert="""#version 330
uniform vec4 rect;
uniform vec4 tr;
out vec2 uv;
void main(){
   vec2 p=vec2(gl_VertexID%2,gl_VertexID/2);uv=p;
   vec2 d=(p-.5)*rect.zw;
   d.x+=d.y*tr.z;
   vec2 world=mat2(tr.x,tr.y,-tr.y,tr.x)*d+rect.xy;
   gl_Position=vec4((world*vec2(1.125,2.)-1.),0.,1.);
}"""
prog=ctx.program(vertex_shader=vert,fragment_shader=Path('comp.glsl').read_text(encoding='utf8'))
postprg=ctx.program(vertex_shader=vert,fragment_shader=Path('finish.glsl').read_text(encoding='utf8'))
vao=ctx.vertex_array(prog,[]);postva=ctx.vertex_array(postprg,[])
postprg['rect'].value=(X,.5,R,1);postprg['tr'].value=(1,0,0,0)
surface=ctx.texture((W,H),4)
surface.repeat_x=surface.repeat_y=False
surface.build_mipmaps(0,6)
surface.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
screen=ctx.framebuffer([surface])
display=ctx.simple_framebuffer((W,H),components=4)
tex={}
def load(key,im):
    data=ctx.texture(im.size,len(im.getbands()),im.tobytes(),alignment=1)
    data.repeat_x=data.repeat_y=False
    data.build_mipmaps();data.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
    tex[key]=data
for f in Path('assets').glob('*.png'):
    with Image.open(f) as src:load(f.stem,src)
def typeset(key,text,font,sz,track=0,stroke=0):
    face=ImageFont.truetype('C:/Windows/Fonts/'+font,sz)
    x,y,x2,y2=face.getbbox(text)
    w=int(sum(face.getlength(a) for a in text)+track*(len(text)-1)+stroke*2+10);h=y2-y+stamp+2*stroke
    im=Image.new("RGBA",(w,h))
    dr=ImageDraw.Draw(im);anchor=stroke+5
    for ch in text:
        dr.text((anchor,stroke+stamp//2-y),ch,font=face,fill="white",stroke_width=stroke,stroke_fill="white")
        anchor+=face.getlength(ch)+track
    load(key,im)
stamp=8
typeset('opening','战双帕弥什','msyhbd.ttc',130,38,2)
typeset('english','PUNISHING   GRAY   RAVEN','bahnschrift.ttf',63,13,1)
typeset('id','露娜·终焉','msyhbd.ttc',124,17,2)
typeset('en','LUNA   /   OBLIVION','bahnschrift.ttf',74,14,1)
typeset('luna','LUNA','impact.ttf',720,-2)
typeset('title','GRAFFITI   CODE','bahnschrift.ttf',74,21,1)
typeset('fan','战双帕弥什   /   同人创作','msyhbd.ttc',61,5)
typeset('name','LUNA    :    OBLIVION','consolab.ttf',82,13)
violet=(.44,.069,1.)
acid=(.837,1.,.026)
cyan=(.05,.92,1.)
red=(1.,.085,.2)
ink=(.029,.021,.068)
white=(1.,1.,1.)
def sat(x):return min(1.,max(0.,x))
def ss(x):
    x=sat(x);return x*x*(3-2*x)
def ease(x):return 1-(1-sat(x))**3
def lerp(a,b,x):return a+(b-a)*x
def xyrot(x,y,ang):return (cos(ang)*x-sin(ang)*y,sin(ang)*x+cos(ang)*y)
def pulse(x,dec=6):return exp(-dec*x) if x>=0 else 0.
def spark(x,half=.15):return exp(-(x/half)**2)
def alpha(add=False):ctx.blend_func=(gl.SRC_ALPHA,gl.ONE if add else gl.ONE_MINUS_SRC_ALPHA)
def draw(key=None,x=X,y=.5,w=R,h=None,a=0,op=1.,col=white,style=0,par=(),reg=(0,0,1,1),slant=0,add=False):
    if op<=0:return
    if key:
        art=tex[key]
        if h is None:h=w*art.height*reg[3]/(art.width*reg[2])
        art.use(location=0)
    if h is None:h=1.
    prog['rect'].value=(x,y,w,h)
    prog['tr'].value=(cos(a),sin(a),slant,0.)
    prog['region'].value=reg
    prog['tint'].value=(*col,min(1.,op))
    prog['mode'].value=style
    prog['param'].value=(*par,*([0]*(4-len(par))))
    if add:alpha(True)
    vao.render(mode=gl.TRIANGLE_STRIP,vertices=4)
    if add:alpha()
def block(col,op=1,x=X,y=.5,w=R,h=1,a=0):draw(x=x,y=y,w=w,h=h,col=col,op=op,a=a,style=6)
def glow(x,y,w,h,col=white,op=1,a=0):draw(x=x,y=y,w=w,h=h,a=a,op=op,col=col,style=7,add=True)
def beam(x,y,w,h,col=white,op=1,a=0):draw(x=x,y=y,w=w,h=h,a=a,op=op,col=col,style=9,add=True)
def ring(x,y,diam,col,op=1,angle=0,span=.982,thick=.027,rough=.11,aspect=1,turn=0):
    draw(x=x,y=y,w=diam,h=diam*aspect,a=angle,col=col,op=op,style=13,par=(turn,thick,rough,span))
def shot(key,z=1.,fx=.5,fy=.5,ang=0,reg=(0,0,1,1),style=0,col=white,op=1,anchor=(X,.5)):
    wh=tex[key].width/tex[key].height*reg[2]/reg[3]
    hh=max(R/wh,1)*z;ww=hh*wh
    dx,dy=xyrot((.5-fx)*ww,(.5-fy)*hh,ang)
    xx,yy=anchor[0]+dx,anchor[1]+dy
    draw(key,xx,yy,ww,hh,ang,op,col,style,reg=reg)
    def wp(x,y):
        u,v=xyrot((x-.5)*ww,(y-.5)*hh,ang)
        return xx+u,yy+v
    return wp
def shatter(x,y,amt,col=white):
    draw(style=14,par=(x-X,y-.5),op=amt,col=col,add=True)
def wipe(b,side=1,color=acid):
    if -1.<b<1.:
        draw(style=16,par=(.5+side*b,.194),col=color)
        draw(style=16,par=(.5+side*b-.13,.046),col=violet)
# Instanced flecks. Geometry and alpha vary with each emitter.
particle_v="""#version 330
in vec4 geom;
in vec4 rgba;
in vec2 param;
out vec4 col;
out vec2 st;
flat out float kind;
void main(){
    vec2 p=vec2(gl_VertexID%2,gl_VertexID/2)-.5;
    vec2 t=p*geom.zw;
    vec2 u=vec2(cos(param.x),sin(param.x));
    vec2 loc=geom.xy+mat2(u.x,u.y,-u.y,u.x)*t;
    gl_Position=vec4(loc*vec2(1.125,2.)-1.,0.,1.);
    st=p*2.;col=rgba;kind=param.y;
}"""
particle_f="""#version 330
in vec4 col;
in vec2 st;
flat in float kind;
out vec4 finalc;
void main(){
    vec2 q=abs(st);float d=dot(st,st);
    float a=1.-smoothstep(.44,1.,d);
    if(kind>0.5)a=(1.-q.x*q.x)*(1.-smoothstep(.05,1.,q.y));
    if(kind>1.5)a=1.-smoothstep(.87,1.,q.y+.36*q.x);
    if(kind>2.5)a=1.-smoothstep(.79,.94,d);
    finalc=col*vec4(1.,1.,1.,a);
}"""
partprg=ctx.program(vertex_shader=particle_v,fragment_shader=particle_f)
partbuf=ctx.buffer(reserve=4000*10*4,dynamic=True)
partvao=ctx.vertex_array(partprg,[(partbuf,'4f 4f 2f /i','geom','rgba','param')])
rr=np.random.default_rng(602)
rand=rr.uniform(0,1,(4000,9))
pal=np.array([acid,cyan,white,violet,(1.,.45,.84)])
def cloud(n,x,y,w,h,a,op,kind=0,col=None,add=False):
    arr=np.empty((n,10),dtype='f4')
    for j,val in [(0,x),(1,y),(2,w),(3,h),(7,op),(8,a),(9,kind)]:arr[:,j]=val
    arr[:,4:7]=pal[np.int32(rand[:n,6]*5)] if col is None else col
    partbuf.write(arr.tobytes())
    if add:alpha(True)
    partvao.render(mode=gl.TRIANGLE_STRIP,vertices=4,instances=n)
    if add:alpha()
def dust(t,n=135,op=.68,vel=.02):
    r,s,m,u,v,k,l,g,w=rand[:n].T
    z=(g**4*.011+.0013)
    cloud(n,(s*R+t*vel*(.66+g)+.02*np.sin(m*21+t))%R,(r-t*(v*.024+.009))%1.,z,z*.89,t*u,op*(.49+.48*np.sin(6.28*m+t*2.7)),col=None,add=True)
def speed(t,n,op=.76,ang=0,up=False):
    r,s,m,u,v,k,l,g,w=rand[:n].T
    lng=.057+.79*m**3
    x=(r*2.8+t*(v+.7)*.93)%2.8-.5
    y=s*1.2-.1+(x-.9)*ang
    if up:x,y=s*2.11-.18,x-.36
    cloud(n,x,y,lng,.0016+.006*k**6,(pi/2 if up else ang),op*(.22+g*.74),1,add=True)
def fire(t,x,y,n=190,ang=0,speed=1,op=1,spread=.79):
    r,s,m,u,v,k,l,g,w=rand[:n].T
    d=(t*(.8+m*.6)+u)%1
    theta=ang+spread*(r-.67)
    vx=np.cos(theta)*(.27+v*.65)*speed;vy=np.sin(theta)*(.27+v*.65)*speed
    xx=x+vx*d;yy=y+vy*d+.12*d**2
    cloud(n,xx,yy,(.008+.077*k**4)*speed,.0012+.005*s**4,np.arctan2(vy+.24*d,vx),op*(1-d)**1.26,1,add=True)
def blast(t,x,y,sz=1,n=390,op=1,paint=False):
    r,s,m,u,v,k,l,g,w=rand[:n].T
    d=np.clip(t*(.69+.64*m)-.19*k,0.,2.)
    a=r*2*pi;dist=(d*.43+1.-np.exp(-d*2.1))*(.17+1.11*v)*sz
    xx=x+np.cos(a)*dist;yy=y+np.sin(a)*dist+.21*d**2
    if paint:
        z=(.0016+.047*g**6)*np.minimum(d*8,1)
        cloud(n,xx,yy,z*(1.+w),z,a,op*(d>0),3,acid)
    else:
        z=.0017+.019*g**6
        cloud(n,xx,yy,z*(2.+s*4),z,a+d*s*2.5,op*(d>0)*np.clip(1.32-d,0.,1.),2)
def frame(f):
    global bt,post,origin,shake
    bt=f/12
    screen.use();screen.clear(.018,.009,.04,1)
    ctx.enable(gl.BLEND);alpha()
    prog['beat'].value=bt
    post=[0.,.00035,1.,0.]
    origin=[.5,.5];shake=0.
    if combat and 11.5<=bt<32:
        battle_cut(bt)
    else:
        timeline(bt)
    display.use()
    ctx.disable(gl.BLEND)
    surface.build_mipmaps(0,6)
    surface.use(0)
    postprg['post'].value=post
    postprg['origin'].value=origin
    postprg['frame'].value=f
    postprg['shake'].value=(shake*sin(f*234.123)*.73,shake*cos(f*88.45))
    postva.render(mode=gl.TRIANGLE_STRIP,vertices=4)
    return display.read(components=4,alignment=1)
def render():
    if '--test' in sys.argv:
        for b in sys.argv[sys.argv.index('--test')+1:]:
            f=round(float(b)*12)
            raw=frame(f)
            subprocess.run([FF,'-loglevel','error','-y','-f','rawvideo','-s',f'{W}x{H}','-pix_fmt','rgba','-i','-','-q:v','2',f'work/frame{f:03d}.jpg'],input=raw,check=True)
        return
    draft='--draft' in sys.argv
    target='work/proof.mp4' if draft else 'output/Luna_Graffiti_Code.mp4'
    cmd=[FF,'-hide_banner','-loglevel','warning','-y','-f','rawvideo','-s',f'{W}x{H}','-pix_fmt','rgba','-r',str(FPS),'-i','-','-i','output/Orbital_Ink.wav','-vf','scale=out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-crf','19' if draft else '16','-preset','veryfast' if draft else 'medium','-threads','7','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart','-metadata','title=涂鸦法则 | 露娜·终焉 · 同人PV','-metadata','comment=Music: Orbital Ink',target]
    if '--share' in sys.argv:
        target='output/Luna_Graffiti_Code_Share.mp4'
        cmd[-1]=target
        cmd[cmd.index('-crf')+1]='20'
        cmd[cmd.index('-preset'):cmd.index('-preset')]=['-maxrate','7250k','-bufsize','13000k']
    if combat:
        cmd[cmd.index('output/Orbital_Ink.wav')]='output/Orbital_Ink_Battle_NoHits.wav'
        cmd[cmd.index('-metadata')+1]='title=涂鸦法则 | 露娜·终焉 · 月轮战斗版 · 无打击音效'
        target=target.replace('proof.mp4','battle-nohits-proof.mp4').replace('Graffiti_Code','Graffiti_Code_Battle_NoHits')
        cmd[-1]=target
    start=time.time()
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:
        for f in range(768):
            enc.stdin.write(frame(f))
            if f%96==0:print('frame',f,'time',round(time.time()-start,1),flush=True)
    if enc.returncode:raise RuntimeError('FFmpeg '+str(enc.returncode))
    print('Done',target,time.time()-start,flush=True)
exec(Path('cuts.py').read_text(encoding='utf8'))
if combat:exec(Path('battle.py').read_text(encoding='utf8'))
if __name__=='__main__':render()

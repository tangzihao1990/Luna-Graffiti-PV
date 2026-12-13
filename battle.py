"""Graffiti Code — the encounter. All timings in quarter notes, 12 frames per beat."""
from scipy.spatial import Delaunay
typeset('lock','T A R G E T    L O C K','consolab.ttf',82,2)

# Each cell keeps its original UVs. On impact it breaks into individually tumbling faces.
frag_v="""#version 330
in vec2 pos;
in vec2 attr;
in vec2 param;
out vec2 tc;
out vec2 lit;
void main(){
  tc=attr;lit=param;
  gl_Position=vec4(pos*vec2(1.125,2.)-1.,0,1);
}"""
frag_f="""#version 330
uniform sampler2D material;
uniform vec3 color;
uniform float time;
uniform int style;
in vec2 tc;
in vec2 lit;
out vec4 outc;
float noise(vec2 p){
 vec3 h=fract(p.xyx*vec3(.1031,.103,.0973));
 h+=dot(h,h.yzx+33.33);
 return fract((h.x+h.y)*h.z);
}
void main(){
 if(style==0){
   vec4 a=texture(material,tc);
   vec3 shell=a.rgb*(.42+.58*abs(lit.x))+.16*vec3(.14,.29,.7)*(1.-abs(lit.x));
   shell+=color*(pow(abs(lit.x),32.)*.4+exp(-time*8.)*.66);
   outc=vec4(shell,a.a*lit.y);
 }else{
   float r=noise(floor(tc*vec2(68.,48.)));
   float q=noise(floor(tc*vec2(25.,88.)));
   float x=tc.x;
   float y=abs(tc.y+.032*sin(24.*x)+r*.055);
   float taper=pow(max(.0,sin(x*3.141592)),.56);
   float b=y/(taper+.002);
   float val=smoothstep(.24,.48,1.-b+.29*q);
   float outer=exp(-b*2.66)*.94;
   float al=val*.83+outer+.51*(1.-smoothstep(.012,.085,abs(b-.9)))*step(.29,r);
   vec3 rgb=mix(color,vec3(.97,.996,1.),1.-smoothstep(.025,.24,b));
   outc=vec4(rgb,min(1.,al)*lit.y);
 }
}"""
frag_prog=ctx.program(vertex_shader=frag_v,fragment_shader=frag_f)
frag_buf=ctx.buffer(reserve=4000*6*4,dynamic=True)
frag_vao=ctx.vertex_array(frag_prog,[(frag_buf,'2f 2f 2f','pos','attr','param')])
def polygon_pass(vertices,col,t,mode):
    frag_prog['color'].value=col
    frag_prog['time'].value=t
    frag_prog['style'].value=mode
    frag_buf.write(np.ascontiguousarray(vertices,'f4').tobytes())
    frag_vao.render(mode=gl.TRIANGLES,vertices=vertices.size//6)
def fragment_mesh(seed):
    rng=np.random.default_rng(seed)
    # Additional tessellation at the core. The outer plates remain large and readable.
    sites=np.vstack([[[0.,0.],[0,1],[1,0],[1,1]],rng.uniform(.002,.998,(86,2)),np.clip(rng.normal(.49,.106,(37,2)),.004,.996)])
    tri=sites[Delaunay(sites).simplices]
    means=tri.mean(axis=1)
    dirs=means-.5
    dirs/=np.sqrt(np.sum(dirs**2,axis=1,keepdims=True))+.001
    speed=rng.uniform(.45,1.54,(len(tri),1))
    vel=np.column_stack((dirs*speed+rng.uniform(-.09,.09,dirs.shape),rng.uniform(-.67,.84,len(tri))))
    axes=rng.normal(size=vel.shape);axes/=np.linalg.norm(axes,axis=1,keepdims=True)
    spin=rng.uniform(-11.,11.,len(tri))
    return tri,means,vel,axes,spin
shards=[fragment_mesh(731+i*119) for i in range(4)]
def broken(x,y,height,angle,age,idx=0,push=0.,power=1.,col=acid,mirror=False,key="drone"):
    if age<0 or age>2.75:return
    # The first three held frames sell the hit. Then gravity takes over.
    d=(.127*age+.873*max(0,age-.19))*.71
    tex[key].use(0)
    tris,centers,vel,ax,spin=shards[idx]
    ratio=tex[key].width/tex[key].height
    scale=np.array([height*ratio*(-1 if mirror else 1),height])
    loc=(tris-centers[:,None,:])*scale
    loc=np.dstack([loc,np.zeros(loc.shape[:2])])
    a=spin*d
    cs=np.cos(a)[:,None,None];sn=np.sin(a)[:,None,None];axis=ax[:,None,:]
    spun=cs*loc+np.cross(axis,loc)*sn+axis*np.sum(axis*loc,axis=2,keepdims=True)*(1.-cs)
    spun*=max(.0,1.-d*.31)
    # Spin in local coordinates, then project into the shot camera.
    world=spun[:,:,:2]+(centers[:,None,:]-.5)*scale
    world=world@np.array([[cos(angle),sin(angle)],[-sin(angle),cos(angle)]])
    world+=vel[:,None,:2]*d*power
    world+=np.array([push*d,.81*d*d-.21*d])
    depth=1.85-spun[:,:,2]-vel[:,2,None]*d
    world*=1.85/np.maximum(depth[:,:,None],.43)
    world+=np.array([x,y])
    light=np.cos(a)+(1.-np.cos(a))*ax[:,2]**2
    al=np.clip((1.54-d+.21*vel[:,2])*2.,0,1)
    order=np.argsort(-depth[:,0])
    vertices=np.concatenate([world,tris,np.repeat(np.stack([light,al],axis=1)[:,None,:],3,axis=1)],axis=2)
    polygon_pass(vertices[order],col,age,0)
def ribbon(path,start,end,width,col=cyan,alpha0=1):
    if end-start<=.003 or alpha0<.008 or width<.0003:return
    # Build a strip around the exact moving centreline of the moon.
    t=np.linspace(0.,1.,53)
    p=np.array([path(lerp(start,end,a)) for a in t])
    delta=np.gradient(p,axis=0)
    norm=np.stack([-delta[:,1],delta[:,0]],axis=1)
    norm/=np.linalg.norm(norm,axis=1,keepdims=True)+.00001
    v=np.empty((len(t),2,6))
    v[:,:,0:2]=p[:,None,:]+norm[:,None,:]*width*np.array([-1.,1.])[None,:,None]
    v[:,:,2]=t[:,None]
    v[:,:,3]=[-1.,1.]
    v[:,:,4]=0.
    v[:,:,5]=alpha0
    verts=np.concatenate([v[:-1],v[1:]],axis=1)[:,[0,1,2,1,2,3]]
    polygon_pass(verts,col,0.,1)
def streak(pos,th,length,width,col,op,tilt=.035):
    x,y=pos
    def line(v):
        return (x+cos(th)*length*(v-.5)-sin(th)*tilt*sin(v*pi),y+sin(th)*length*(v-.5)+cos(th)*tilt*sin(v*pi))
    ribbon(line,0.,1.,width,col,op)
    beam(x,y,length,width*4,col,.57*op,th)
def moon(x,y,h,angle,turn=0,op=1.,ghost=False):
    # Turn into and out of the screen. Positive z is towards the viewer.
    w=h*.823*max(.166,abs(cos(turn)))
    draw('arc',x,y,w,h,angle,op,cyan if ghost else white,style=1 if ghost else 0)
    if not ghost:
        dx,dy=xyrot(-.239*w,-.114*h,angle)
        glow(x+dx,y+dy,.95*h,.256*h,cyan,.76*op,angle+.15)
def sweep(path,d,h,col,rot=0.,speed0=1.,span=.54,bank=.57):
    if d<0 or d>1.62:return
    u=min(d,1.15)
    x,y=path(u)
    alpha0=1.-ss((d-1.)/.58)
    ribbon(path,max(0.,d-span),u,.116*h*(1.-.36*d),col,alpha0)
    ribbon(path,max(0.,d-span*.93),u,.019*h,white,alpha0*.96)
    if d>1.16:return
    for i in (2,1,0):
        t=max(0.,u-.029*i)
        xx,yy=path(t)
        moon(xx,yy,h*(.72+.32*t),rot+speed0*t,bank+.48*sin(t*4),.18 if i else 1,i!=0)
def sentinel(x,y,h,a,age,idx=0,push=.26,power=1.,col=acid,mirror=False):
    # Treat the red optical core as the pivot of each target.
    sign=-1 if mirror else 1
    dx,dy=xyrot(-.236*h*sign,.045*h,a)
    cx=x-dx;cy=y-dy
    if age<0:
        draw('drone',cx,cy,h*sign,h,a)
        glow(x,y,.97*h,.63*h,red,.74+.24*sin(12*age))
        beam(x,y,1.89*h,.096*h,red,.79*spark(age+.41,.43),a-.13)
    else:
        broken(cx,cy,h,a,age,idx,push,power,col,mirror)
def shock(pos,d,ang,col=acid,force=1.,size=1.,length=2.96):
    global shake
    if d<0 or d>2.5:return
    x,y=pos
    a=exp(-3.3*d)
    streak(pos,ang,length*size,.051*size*(.28+a),col,ss(1.-d/.83),0)
    glow(x,y,1.72*size,1.19*size,col,a*.93)
    glow(x,y,.82*size,.84*size,white,exp(-5*d))
    ring(x,y,(.113+ease(d/1.14)*1.23)*size,col,exp(-2.98*d),ang,.987,.035,.083,.86)
    n=198
    rr0,rr1,rr2,rr3,rr4,rr5,rr6,rr7,rr8=rand[:n].T
    th=ang+np.pi*np.floor(rr0*2)+(rr2-.5)*np.pi*rr1
    u=np.maximum(.0,d-.092*rr3)
    dist=(1-np.exp(-2.64*u))*(.061+rr4**2*size)*(.87+.3*rr5)
    ax=x+np.cos(th)*dist;ay=y+np.sin(th)*dist+.175*u*u
    cloud(n,ax,ay,(.014+.146*rr7**3)*size*np.exp(-3*u)+.004,.0024+.009*rr6**4,th,np.exp(-1.9*u)*(u>0),1,col=col,add=True)
    cloud(n,ax,ay,.006+.02*rr2**6,.003+.012*rr6**3,th+rr8*u*6,np.exp(-1.74*u)*(u>0),2)
    amp=force*exp(-4.4*d)
    shake=max(shake,.019*amp)
    post[1]=max(post[1],.005*amp)
    post[2]+=amp*.21
def cast(cel,x,y,h,ang=0.,style=0,col=white,op=1):
    # Register the cels at Luna's eyes instead of the atlas boundaries.
    xa,ya,xb,yb,px,py=((0,0,572,618,390,104),(589,0,1160,609,1007,103),
                       (0,618,609,1254,386,728),(611,613,1254,1254,1018,731))[cel]
    scale=h/620.
    dx,dy=xyrot(((xa+xb)*.5-px)*scale,((ya+yb)*.5-py)*scale,ang)
    rect=(xa/1254,ya/1254,(xb-xa)/1254,(yb-ya)/1254)
    draw("cast",x+dx,y+dy,(xb-xa)*scale,(yb-ya)*scale,ang,op,col,style,reg=rect)
def conductor(key,x,y,h,ang=0.,col=white,mode=0,opacity=1):
    # Both cels pivot about the eyes on the held camera.
    px,py=(.504,.153) if key=='finisher' else (.504,.125)
    dx,dy=xyrot((.5-px)*h,(.5-py)*h,ang)
    draw(key,x+dx,y+dy,h,h,ang,opacity,col,mode)
def pull(x,y,t,scale,op=1,col=None):
    r,s,m,u,v,k,l,g,w=rand[:180].T
    z=(r-t*.86)%1
    phi=s*2*pi+z*.27
    radius=scale*z*(.31+m)
    cloud(len(r),x+radius*np.cos(phi),y+radius*np.sin(phi),(.006+.06*u**3)*z,.002+.006*w**3,phi,op*np.sin(z*pi)**.7,1,col=col,add=True)
def stage(z,x,y,a=0,gain=.82):
    # Break up the perfect vanishing point by drifting the camera in opposite directions.
    c=(gain*.89,gain*.87,gain)
    sh=shot('arena',z,x,y,a,col=c)
    px,py=sh(.5,.565)
    glow(px,py,.72,.4,cyan,.34)
    return px,py
def battle_cut(b):
    global shake,origin,post
    if b<14:
        # Match the nozzle angle to the raised fingers. The first glint cues the enemy.
        d=b-11.5;u=d/2.5
        z=1.14+.31*exp(-3*d)+.61*u**3
        fx=.551+.073*u**3
        fy=.418-.106*u**3
        sh=shot('summon',z,fx,fy,.021-.054*ss(u))
        xx,yy=sh(.706,.109)
        glow(xx,yy,.973,.754,acid,.33+.57*spark(d-.5)+.72*spark(d-2.1))
        beam(xx,yy,1.2,.128,acid,.74*spark(d-.5),.022)
        ring(xx,yy,.83+.48*ease(d/2),cyan,.69*ss(d/.54),-.33,.64,.014,.065,.314,turn=d*.66)
        ring(xx,yy,1.03+.31*u,acid,.81*ss(d/.64),-.33,.38,.019,.1,.314,turn=.1-d*.56)
        pull(xx,yy,d*.49,.68,.93)
        dust(d,113,.62)
        post[0]=.076*pulse(d)+.094*u**9
        post[1]=.00068
        origin=[xx/R,yy]
    elif b<16:
        # A mechanical iris answers from the shadows.
        d=b-14;u=d/2.
        stage(1.23+.55*u,.484,.495,-.079+.064*u,.49)
        for j in [1,-1]:
            sentinel(X+j*(.514+.38*u),.56-.14*u*j,.248+.17*u,.51*j,-1.,mirror=j<0)
        h=.244+.669*ease(u*1.43)+1.66*u**6
        x=X-.139+.116*ease(u);y=.49-.015*u
        sentinel(x,y,h,.283-.36*u,-1.+u*.99)
        draw(x=x,y=y,w=h*.51,h=h*.59,a=-.1,op=.76,col=red,style=8,par=(.137,),add=True)
        shatter(x,y,.87*u,red)
        draw(style=19,par=(-.092,.186+.107*ss(d/.39)-.31*ss((d-1.39)/.55)))
        if d<1.52:
            draw('lock',X,.889,.387+.046*u,col=acid)
            draw(x=X,y=.836,w=.213,h=.045,style=20,op=.83)
        if d>=1.75:
            draw(x=X,y=.5,w=.233,h=.233,style=17,col=acid,a=-.185)
        post[3]=.38*spark(d-.48)+.59*spark(d-1.83)
        post[1]=.0013;post[0]=.065*pulse(d)+.102*u**8
    elif b<20:
        # The first exchange. Left-to-right screen direction until the camera reverse.
        d=b-16;u=d/4
        stage(1.204+.218*exp(-d*2.)+.107*u,.486+.074*u,.47+.036*u,-.036+.061*u,.80)
        dust(d,115,.54,-.11)
        c=0 if d<.65 else (1 if d<1.33 else (2 if d<2.33 else 3))
        x=.499+.123*exp(-2.68*d)-.065*sin(1.48*d)+.052*ease((d-1.31)/.37)
        x+=.045*ease((d-2.30)/.33)-.032*spark(d-2.25,.22)
        y=.31-.111*ease(d/1.68)+.064*ss((d-1.36)/.61)+.023*sin(d*3.05)
        y+=.049*spark(d-2.7,.4)
        h=.791-.054*ease(d)+.054*u
        a=.052*sin(d*2.57)
        # Lower orbit accelerates into the throw.
        w=sat((d-1.14)/.86)
        p1=(1.277,.334); p2=(1.112,.622)
        p1x=p1[0]+.824*(1.-ease(d/2.))
        p2x=p2[0]+.908*(1.-ease((d-.43)/2.57))
        sentinel(p1x,p1[1]+.128*(1.-ss(d/2)),.452,-.017,d-2.,0,.56,.69,cyan)
        sentinel(p2x,p2[1]-.121*(1.-ss(d/2.89)),.342,.29,d-3.,1,.37,.88,acid)
        if d<1.37:
            t=d/1.37
            moon(.28-.06*sin(t*pi),.47-.233*t,.55,t*2.3-.86,.69)
            ring(.435,.45,.98,cyan,.78,2.9*t,.55,.018,.073,.65)
        def up(s):return (.278+1.907*s,.237+.392*s-.109*sin(s*pi))
        def low(s):return (.335+1.697*s,.711-.252*s+.027*sin(s*pi))
        if d<2.34:
            moon(.348+.097*sin(1.4*d),.68+.047*sin(3.*d),.462,-1.91-.48*d,.81)
        # The upper arc starts on the far side of her shoulder. Keep her face
        # and casting arm above its ribbon throughout the swing.
        sweep(up,(d-1.37)/1.199,.504,cyan,1.46,7.36,.56,.534)
        shock(p1,d-2.,.189,cyan,.83,.82,1.88)
        for start,old,shade in [(1.33,1,cyan),(2.33,2,acid)]:
            if 0<=d-start<.31:
                cast(old,x-.05,y-.025,h,a,1,shade,.39*(1.-(d-start)/.31))
        cast(c,x,y,h,a)
        if d>=1.33:
            ix,iy=x+.342*h,y+.039*h
            shade=cyan if c==2 else acid
            launch=d-(1.33 if c==2 else 2.33)
            glow(ix,iy,.88,.45,shade,.96*pulse(launch,2.9))
            beam(ix,iy,1.1,.06,shade,.64*pulse(launch,2.4),-.094)
        sweep(low,(d-2.34)/1.439,.533,acid,3.25,-5.39,.66,.711)
        shock(p2,d-3.,-.208,acid,.89,.88,2.21)
        speed(d,63,.36+.36*w,-.106)
        post[0]=.12*pulse(d)+.024*pulse(d-2)+.018*pulse(d-3)+.114*u**9
        post[1]+=.0004
        wipe(d*1.74,1)
    elif b<22:
        # Return sweep. Her hand and the paint streak lead the cut right-to-left.
        d=b-20;u=d/2
        sh=shot('snap',1.17+.32*exp(-4*d)+.143*u**4,.553+.032*u,.498-.022*u,.076-.11*u)
        x,y=sh(.656,.41)
        glow(x,y,.74,.148,red,.58*pulse(d,1.7),-.323)
        shatter(x,y,.53,bluewhite)
        x0,y0=sh(.67,.622)
        dx,dy=sh(.08,.956)
        tx,ty=sh(.94,.52)
        beam(x0,y0,1.95,.083,acid,.77,-.248)
        ribbon(lambda s:(lerp(dx,tx,s),lerp(dy,ty,s)-.024*sin(pi*s)),.01,.99,.033,acid,.62)
        speed(-d,115,.43,-.281)
        # Name in the corner of the ink field
        block(ink,1,.35,.149,.499,.123,-.086)
        block(acid,1,.104,.171,.008,.123,-.086)
        draw('id',.332,.125,.326,a=-.086,col=white,slant=-.13)
        draw('en',.345,.186,.311,a=-.086,col=acid)
        post[0]=.18*pulse(d)+.13*u**7;post[1]=.0008
        sweep(lambda s:(2.32-2.99*s,.247+.741*s), (d-1.45)/.566,1.21,acid,-1.16,3.16,.39,1.031)
    elif b<24:
        # Reverse angle as the second moon curves back towards us.
        d=b-22;u=d*.5
        stage(1.53-.21*ease(u),.624-.221*u,.501,-.124+.21*u,.72)
        speed(-d*1.69,182,.72,-.19)
        def return_path(q):return (2.25-2.79*q,.206+.718*q-.113*sin(pi*q))
        for idx,(when,h0,a0) in enumerate([(.75,.40,-.24),(1.25,.64,-.397)]):
            v=d-when
            x0,y0=return_path(when/2)
            x=x0-.48*max(0,-v)**1.45
            sentinel(x,y0-.36*min(v,0)**2,h0*max(.42,1.+.46*min(0,v)),a0+.44*min(v,0),v,1+idx,-.636,1.04,acid,True)
        sweep(return_path,u,.786,acid,-1.435,-6.34,.48,.46)
        for j,k in enumerate([.75,1.25]):
            shock(return_path(k/2),d-k,-.201-.11*j,acid,.91,.95)
        post[0]=.12*exp(-3*d)+.121*u**8
        post[1]+=.00083
        wipe((b-24)*1.98,-1,violet)
    elif b<26.5:
        # X stance then a release on the off-beat. Inked afterimages between held cels.
        d=b-24;u=d/2.5
        draw(style=10)
        draw('luna',X-.19+.29*u,.49,2.06,.74,-.169,.93,acid,slant=-.18)
        draw(style=18,op=.62*(1.-ss(d/1.65)))
        t=d-1.5
        z=1.57+.714*exp(-3.5*d)+.35*ss(d/1.5)-.871*ease(t/.525)+.271*u**9
        y=.324-.082*(1.-exp(-d*2.))+.018*sin(d*3.)-.018*ease(t/.39)
        theta=.04*exp(-3*d)-.065*sin(d*1.71)
        rad=.493+.171*ss(d/1.5)+.35*ease(t/.55)
        for side in (-1,1):
            moon(X+side*rad,.494+.062*side*sin(5*d),.813,side*1.3+d*3.8,.8+.45*sin(d*3.))
        if t>=0 and t<.332:
            conductor('finisher',X,y,z,theta,cyan,1,.45*(1.-t/.332))
        k='release' if t>=0 else 'finisher'
        conductor(k,X+.028,y+.017,z*1.009,theta,violet,1)
        conductor(k,X,y,z,theta)
        if t<0:
            pull(X,y+.07*z,d*.77,.913,.83)
            for side in (-1,1):
                wx,wy=xyrot(side*.138*z,.007*z,theta)
                glow(X+wx,y+wy,.453,.357,cyan if side==1 else acid,ss(d/1.38))
        else:
            for side in (-1,1):
                wx,wy=xyrot(side*.404*z,.099*z,theta)
                col=cyan if side==1 else acid
                glow(X+wx,y+wy,.515,.421,col,.74)
                def spray_arc(q):
                    return X+wx+side*.67*q,y+wy-.18*sin(q*pi)+.062*q
                ribbon(spray_arc,0.,ease((t+.04)/.55),.044,col,.97)
                ring(X+wx,y+wy,.097+.39*ease(t/.73),col,.88*exp(-1.72*t),side*3.2*t,.79,.018,.18)
            blast(t*1.41,X,.617,1.141,227,.8)
        shatter(X,y,.252+.582*pulse(t,3.))
        post[2]=1.+.265*pulse(t,4.)
        post[0]=.12*pulse(d)+.106*pulse(t)+.092*u**12
        post[1]=.00062+.002*pulse(t)
        wipe((b-24)*1.98,-1,violet)
    elif b<30.25:
        # Two luminous paths converge on the core. Suspend time briefly at the collision.
        d=b-26.5;u=d/3.75
        t=d-1.5
        sh=stage(1.18+.148*ease(d/1.5)+.106*ease(t),.5,.486,.049*cos(d*1.314),.66)
        xx,yy=X,.477
        h=.515+.316*ease(d/1.59)
        ang=.62*min(d,1.50)
        if t<0:
            for j in (1,-1):
                ring(xx,yy,h*(1.42+.12*j),red,.88,t*j*2.1,.427,.014,.072,1,turn=.141*j)
            draw('core',xx,yy,h,h,ang)
            glow(xx,yy,.879,.655,red,.74+.183*cos(11*d))
            beam(xx,yy,1.527,.056,red,.83)
            pull(xx,yy,d*.384,1.28,.72,red)
            shake=.002*ss(d)
        else:
            # A shape match through the split reveals Luna, already motionless in the air.
            hh=.291+.362*ease((t-.208)/1.817)
            lx,ly=X,.437-.192*ease(t/1.6)
            ring(lx,.486,hh*1.51,cyan,.664,-t*2.63,.934,.011,.12)
            conductor('release',lx,ly,hh,0)
            broken(xx,yy,h,ang,t,3,0.,1.21,acid,False,'core')
        for j in (-1,1):
            a0=j*.594
            def crossing(q):
                return (xx-j*2.38*(q-.5),yy+1.585*(q-.5))
            # The two moons move in opposite screen directions.
            q=.5+(.337*t if t<0 else .61*max(0,t-.086)+.14*min(.086,t))
            col=acid if j>0 else cyan
            if q<1.55:
                sweep(crossing,q,.76,col,-j*3.24,j*6.19,.52,.667)
            if t>=0:
                shock((xx,yy),t,a0,col,1.04 if j==1 else .33,1.36)
                streak((xx,yy),a0,2.91,.046,col,.87*(1.-ss(t/.91)),0.)
        if t>=0:
            if t<.0833:
                # A single violet / white ink accent on contact.
                block(ink,.759)
                draw('core',xx,yy,h,h,ang,1.,(.43,.1,.93),1)
                for j in (-1,1):streak((xx,yy),j*.594,2.88,.052,acid if j==1 else cyan,1.,0.)
            glow(xx,yy,2.08,1.54,white,.644*exp(-3*t))
            shatter(xx,yy,.75*exp(-1.634*t))
            dust(d,193,.91)
            if t>.38:
                for side in (-1,1):
                    moon(xx+side*(.416+.659*exp(-3.9*(t-.38))),.526+side*.128*sin(t*3.),.478+.127*sin(2*t),.184+t*1.747+(pi if side==1 else 0),.379)
            post[0]=.105*pulse(t-.083,5)+.09*u**12
        post[1]+=.00085
        wipe((b-30.25)*1.51,-1,cyan)
    else:
        # Punch into her gaze to carry the motion into the spray can scene.
        d=b-30.25;u=d/1.75
        sh=shot('awake',2.06+.22*u+.33*u**5,.449+.043*u,.452,-.021+.088*u,style=2 if 1.22<d<1.43 else 0)
        draw(style=19,par=(-.119,.202-.046*u-.151*ss((u-.84)/.16)))
        if d<1.64:
            speed(d,76,.41,-.119)
            x,y=sh(.475,.433)
            glow(x,y,1.22,.23,red,.49,-.16)
        post[1]=.0016
        post[3]=.55*spark(d-1.39,.14)+.53*spark(d-1.68,.18)
        post[0]=.093*pulse(d,5)
        wipe((b-30.25)*1.51,-1,cyan)

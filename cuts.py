bluewhite=(.47,.98,1.)
# Each beat is exactly 12 frames. Position and velocity are evaluated before compositing.
bridge=(.501,.502,.498,.497)
skate=(.001,.001,.498,.497)
can=(.501,.001,.498,.497)
rim=(.001,.502,.498,.497)
chase=(0,.001,1,.497)
attack=(0,.502,1,.497)
def road(t,phase=0,close=False):
    v=t*.82+phase
    z=sat(t/4)
    if not close:
        ht=.405+.125*z+.047*ease(t/.5)
        cx=1.48-.33*ease(t/.59)-.44*z-.082*sin(t*1.6)
        cy=.806-.03*z
        ang=-.017-.038*sin(t*1.17)
    else:
        ht=.84+.71*z**2+.19*exp(-t*5.)
        cx=X+.014+.19*z-.09*sin(t*2.2)
        cy=.838+.40*z**2
        ang=.053*sin(t*1.41)
    # tracking camera, depth: skyline, viaduct, wet racing strip, reflection, skater, light fixtures
    draw('city',X,.5,2.08,1.24,ang,style=11,par=(v,.627))
    speed(v,135,.47,ang)
    k=round(t*6)%6
    y0=(0,0,424,424,839,839)[k]
    feet=(376,375,809,810,1238,1238)[k]
    x0=(0,627)[k%2]
    reg=(x0/1254,y0/1254,.5,(feet-y0)/1254)
    wd=ht*1.585
    if close:
        reg=(0,0,1,1);wd=ht*1.777
    key='cruise' if close else 'cycle'
    xx=cx-.22*wd
    yy=cy-ang*wd*.22
    beam(xx+.41,yy,.96,.039,cyan,.98,ang)
    beam(xx+.88,yy-.055,1.31,.022,acid,.86,ang-.038)
    beam(xx+.87,yy-.062,1.43,.044,violet,.86,ang-.093)
    # Glints and ground reflection
    draw(key,cx,cy+ht*.29,wd,-ht*.58,ang,.23,(.48,.74,1.),5,(1.05,),reg)
    glow(xx,yy,1.13,.32,cyan,.84,ang)
    draw(key,cx,cy-ht*.5,wd,ht,ang,reg=reg)
    fire(v*1.7,xx+.043,yy-.008,125,ang-.012,.84,.94,.48)
    glow(xx+.043,yy-.01,.65,.093,cyan,.62,ang)
    draw(x=X,y=.5,w=2.13,h=1.22,a=ang,style=12,par=(v,))
    speed(v*1.27,43,.7,ang-.02)
    post[0]=.09*pulse(t)+.067*ss((t-3.6)/.4)
    post[1]=.00125+.004*pulse(t)
def orbit(x,y,r,theta,h,stretch=1.,ghost=False,depth=0):
    for j in range(2):
        a=theta+j*pi
        z=1+depth*sin(a)
        xx=x-r*cos(a)
        yy=y-r*sin(a)*stretch
        draw('arc',xx,yy,h*.79*z,h*z,a,op=.18 if ghost else 1.,col=cyan if ghost else white,style=1 if ghost else 0)
        if not ghost:
            dx,dy=xyrot(-.191*h*z,-.11*h*z,a)
            glow(xx+dx,yy+dy,.8*h*z,.23*h*z,cyan,.83,a)
def timeline(b):
    global post,origin,shake
    # A. Headphones on.
    if b<3:
        u=b/3
        a=-.031+.037*u
        sh=shot('inserts',1.09+.15*u,.512+.055*u,.52-.08*u,a,bridge)
        block(ink,.245+.38*ss((b-.37)/1.51))
        dust(b,93,.71,-.027)
        dx=sin(b*1.91)*.004
        alpha0=ss((b-.18)/.43)*(1.-ss((b-2.58)/.31))
        draw('opening',X,.474,.535+.059*u,a=-.016,op=alpha0,slant=-.17)
        draw('english',X,.564,.432+.055*u,op=alpha0,col=acid)
        for j in (-1,1):
            block(acid,alpha0,X+j*(.324+.096*u),.477,.012,.064,-.21)
            block(acid,alpha0,X+j*(.35+.096*u),.477,.004,.064,-.21)
        post[3]=spark(b-.392,.115)*.63+spark(b-2.88,.13)*.91
        post[2]=ss((b+.08)/.45)
        post[0]=.035*exp(-2*b)+.155*ss((b-2.72)/.28)
        wipe((b-3)*1.39,-1,cyan)
    elif b<10:
        d=b-3; u=sat(d/5)
        # Close up at first, see hand and cap, then tighten once more before eye opens
        key='phones' if b<8 else 'awake'
        zoom=1.082+.55*exp(-1.43*d)+.086*u**2+.38*ss((b-6.4)/1.66)
        x=.517+.118*exp(-d*1.41)-.037*u
        y=.484-.058*exp(-d*.95)-.047*u
        if b>=8:
            j=b-8
            zoom=1.71+.37*exp(-j*6)+.19*j**1.6
            x=.475-.009*ss(j/2);y=.433-.015*j
        sh=shot(key,zoom,x,y,.028-.044*u)
        x,y=sh(.745,.35)
        for hit in (3,4.5,6,7,7.5):
            k=b-hit
            if 0<=k<1.49:
                r=.374*zoom*(1+.64*ease(k/1.5))
                draw(x=x,y=y,w=r*.77,h=r*1.09,a=-.238,op=.58*(1-k/1.5)**1.6,col=acid if hit in (3,6,7.5) else cyan,style=8,par=(.11,),add=True)
                glow(x,y,.83,.37,acid,.23*exp(-3*k),-.09)
        dust(b,105,.47)
        post[0]=.108*exp(-5*d)
        if b>=8:
            j=b-8;px,py=sh(.47,.434)
            glow(px,py,1.19,.39,red,.9*exp(-2.2*j),-.25)
            beam(px,py,1.51,.042,red,.89*exp(-2.3*j),-.25)
            glow(px,py,.23,.16,white,.85*exp(-3*j),-.25)
            post[0]=.17*exp(-5*j)+.083*ss((j-1.6)/.4)
            post[1]=.007*exp(-6*j)+.0008
            post[2]=1+.42*exp(-6*j)
            shake=.011*exp(-3*j)
        wipe((b-3)*1.39,-1,cyan)
    elif b<11.5:
        d=b-10;u=d/1.5
        sh=shot('inserts',1.247+.49*u,.491-.085*u,.449-.126*u,-.062+.125*u,can)
        x,y=sh(.36,.219)
        fire(d*2.1,x,y,460,pi,1.04,.92,.52)
        glow(x,y,.62,.29,cyan,.68)
        post[0]=.071*exp(-4*d)+.14*u**8
        post[3]=.42*exp(-4*d)
        shake=.012*exp(-5*d)
    elif b<14:
        d=b-11.5;u=d/2.5
        sh=shot('inserts',1.24+.44*exp(-2.05*d)+.12*u,.567-.09*u,.552+.044*u,-.031+.04*u,skate)
        x,y=sh(.627,.737)
        fire(d*1.42,x,y,235,-.084,1.14,.94,.71)
        glow(x,y,.8,.245,bluewhite,.93)
        beam(x-.11,y,1.41,.03,cyan,.73,-.043)
        xx,yy=sh(.639,.593)
        draw(x=xx,y=yy,w=.349,h=.47,style=8,col=cyan,a=.4,par=(.076,),op=.74,add=True)
        speed(d,67,.4,-.04)
        post[0]=.12*pulse(d)+.112*u**7;post[1]=.00139
        shake=.018*pulse(d,4)+.002
    elif b<16:
        d=b-14;u=d/2
        sh=shot('dash',1.27+.28*ss(u),.435+.048*u,.512+.022*u,.099-.148*u,chase,3)
        block(violet,.13)
        draw(style=19,par=(-.107,.06+.184*ss(d/.4)-.25*ss((d-1.36)/.41)))
        if d<1.59:
            draw('name',X,.873,.476+.06*u,col=acid)
            draw(x=X,y=.805,w=.175,h=.043,style=20,op=.86)
        else:
            draw(x=X,y=.5,w=.28,h=.28,style=17,col=acid,a=-.25)
        post[3]=.31*spark(d-.48)+.48*spark(d-1.34)+.88*spark(d-1.98)
        post[1]=.002;post[0]=.12*pulse(d)+.093*u**7
    # B. Skating / title break / low chase
    elif b<20:
        d=b-16
        road(d,.119)
        wipe((b-16)*1.7,1)
        post[2]=1+.36*pulse(d)
    elif b<22:
        d=b-20;u=d/2
        draw(style=10)
        draw('luna',X-.143+.24*u,.487,1.81+.31*exp(-4*d),.67,-.139,1.,acid,slant=-.22)
        speed(d,69,.79,-.14)
        z=.767+.417*exp(-5*d)+.086*u
        cx=X+.18-.18*ease(u)-.27*u**6
        for i,col in [(2,ink),(1,cyan)]:
            draw('cruise',cx+.058*i,.517-.017*i,z*R,z,-.13,col=col,style=1)
        draw('cruise',cx,.517,z*R,z,-.13)
        fire(d,1.-.24*u,.87,93,-.13,.89,.87,.49)
        block(ink,1,1.422,.868,.436,.117,-.129)
        block(acid,1,1.21,.897,.006,.117,-.129)
        draw('id',1.405,.847,.301,a=-.129,col=white,slant=-.13)
        draw('en',1.419,.907,.269,a=-.129,col=acid)
        post[0]=.118*pulse(d)+.119*u**7;post[3]=.44*pulse(d)
    elif b<24:
        d=b-22;u=d/2
        sh=shot('dash',1.31-.21*ease(u)+.15*u**5,.56-.045*u,.484+.035*u,.096-.126*u,chase)
        x,y=sh(.31,.862)
        fire(d*1.41,x,y,150,2.5,.98,.94,.72)
        glow(x,y,.81,.22,acid,.84,-.62)
        xx,yy=sh(.68,.601)
        shatter(xx,yy,.86)
        post[0]=.04+.11*pulse(d,4)+.123*u**6;origin=[.68,.56]
        shake=.004
    elif b<27:
        d=b-24;u=d/3
        sh=shot('dash',1.51-.34*ease(u)+.29*u**4,.361+.069*ss(u),.493+.019*u,-.092+.121*u,attack)
        x,y=sh(.373,.451)
        glow(x,y,.84,.162,red,.65*pulse(d,1.5),-.319)
        speed(d,67,.53,-.267)
        shatter(.59,.58,.75,bluewhite)
        post[0]=.023+.094*pulse(d,4)+.105*u**6;origin=[.32,.48]
        post[1]=.0014;shake=.003
        wipe((b-27)*1.83,-1,violet)
    elif b<30:
        d=b-27
        road(d,3.415,True)
        wipe((b-27)*1.83,-1,violet)
    elif b<32:
        d=b-30;u=d/2
        sh=shot('awake',2.06+.22*u+.33*u**5,.449+.043*u,.452,-.021+.088*u,style=2 if 1.42<d<1.67 else 0)
        draw(style=19,par=(-.119,.202-.046*u-.151*ss((u-.84)/.16)))
        if d<1.72:
            speed(d,76,.41,-.119)
            x,y=sh(.475,.433)
            glow(x,y,1.22,.23,red,.49,-.16)
        post[1]=.0016
        post[3]=.55*spark(d-1.5,.14)+.53*spark(d-1.94,.18)
        post[0]=.093*pulse(d,5)
    # C. Aerosol smothers lens; the sprayed symbol match cuts to the hub.
    elif b<36:
        d=b-32;u=sat(d/2.8)
        z=1.059+.393*exp(-3.21*d)+.243*ss((u-.37)/.63)
        sh=shot('spray',z,.497+.081*exp(-2.57*d)-.064*ss((u-.37)/.63),.497-.02*u,.012-.05*u)
        dust(d,160,.45)
        post[0]=.117*pulse(d,5)
        x,y=sh(.264,.456)
        glow(x,y,.47,.19,acid,.45+.43*spark(d-2))
        if d>=1.83:
            k=d-1.83
            blast(k,x,y,1.46,1000,1,True)
            draw(style=15,col=acid,par=(max(0,k-.15)*1.92,x-X,y-.5))
            post[0]+=.048*spark(k-.54,.28)
        if d>=2.68:
            k=d-2.68
            z=.638+.58*exp(-5*k)+.065*k
            draw(x=X,y=.5,w=z,h=z,style=17,col=ink,a=-.316+.146*k,op=ss(k/.19))
            post[3]=.47*spark(d-3.83)
    elif b<37.75:
        d=b-36;u=d/1.75
        # Match cut through the yellow round emblem
        sh=shot('inserts',2.77-1.53*ease(u),.22+.202*ease(u),.642-.088*ease(u),.069-.112*u,rim)
        x,y=sh(.239,.645)
        glow(x,y,.47,.51,acid,.42)
        shatter(x,y,.56,cyan)
        post[0]=.135*pulse(d,3)+.103*u**6
        post[3]=.37*pulse(d,4)
    elif b<40:
        d=b-37.75;u=d/2.25
        draw(style=18)
        z=.98-.26*ease(u)+.73*u**5
        glow(X,.5,1.72,1.76,violet,.54)
        ring(X,.5,z*1.46,cyan,.91,-d*.68,.88,.009,.03)
        ring(X,.5,z*1.38,acid,.97,d*.78,.76,.028,.12)
        orbit(X,.5,z*.239,d*2.37-.72-.148,z,.91,True)
        orbit(X,.5,z*.239,d*2.37-.72,z,.91)
        blast(d*.64,X,.51,1.,320)
        post[0]=.043+.134*u**5
        post[1]=.0019;post[3]=.65*u**7
    # D. Jump, orbital arc and climax
    elif b<43:
        d=b-40;u=d/3.
        bg=shot('city',1.49,.457+.115*u,.605-.215*ease(u),-.101+.146*u,col=(.755,.67,.88))
        speed(d*1.24,167,.79,up=True)
        x=X+.174-.217*ease(u);y=.493+.587*exp(-4.57*d)-.07*u+.157*u**4
        z=.68+.282*ss(u)+.33*u**6
        t=1.47+1.28*ease(u)+.94*u
        glow(x,y,2.29,1.77,violet,.76)
        ring(x,y,1.6,acid,.924,t,.87,.031,.098,.44)
        ring(x,y,1.8,cyan,.83,t-.12,.76,.011,.085,.45)
        orbit(x,y,.578,t-.074,.732,.69,True,.31)
        orbit(x,y,.578,t,.732,.69,False,.31)
        for i in (2,1):
            draw('leap',x,y+.074*i,z*.75,z,-.34+.284*ease(u),op=.33*(1.-u),col=violet if i==2 else cyan,style=1)
        draw('leap',x,y,z*.75,z,-.34+.284*ease(u))
        shatter(x,y,.36)
        blast(d*.43,x,y,1.29,410,.881)
        post[0]=.098*pulse(d,4)+.135*u**6;post[1]=.0013
        post[2]=1.+.54*pulse(d,5)
    elif b<46:
        d=b-43;u=d/3
        draw(style=10)
        # Graphic close-up, displaced typography and two blade passes in different planes.
        draw('luna',X-.16+.39*u,.49,2.02,.88,-.113,.79,white,slant=-.18)
        speed(d,114,.738,-.091)
        h=1.63+.269*exp(-2.87*d)+.432*u**2
        x=X-.16+.184*u
        y=.658+.102*u
        angle=.193-.284*u
        draw('leap',x+.044,y+.015,h*.75,h,angle,col=acid,style=1)
        draw('leap',x,y,h*.75,h,angle)
        for j in (0,1):
            q=sat((d-.09-1.85*j)/.83)
            xx=lerp(2.84,-.84,q)
            yy=.68-.3*j
            if 0<q<1:
                draw('arc',xx,yy,1.14,1.42,-.9+.4*q+j*pi)
                beam(xx,yy,1.89,.18,cyan,.8,-.27)
        shatter(X,.43,.39)
        post[0]=.121*pulse(d,4)+.132*u**8;post[1]=.0017
    elif b<48:
        d=b-46;u=d/2
        draw(style=18)
        z=.842-.585*ss(u)
        a=.24+d*2.8
        glow(X,.5,1.92,1.21,violet,.73)
        ring(X,.5,z*1.5,acid,.83,a,.914,.018,.069)
        orbit(X,.5,z*.333,a,z*.92,.72)
        draw('leap',X,.5,.75*z,z,-.07+.12*u,style=1,col=ink)
        draw(x=X,y=.485,w=z*.134,h=z*.134,a=.02,style=17,col=acid)
        shatter(X,.5,.93)
        post[0]=.088
        post[1]=.0017+.003*u**6
        post[2]=1-ss((u-.65)/.28)
    elif b<55.75:
        d=b-48;u=d/7.75
        # One slow pullback: the full pose from the supplied screenshot.
        q=exp(-1.7*d)
        z=1.009+q*.94+.167*(1-u)**3+.081*ss((u-.68)/.31)+.293*ss((u-.912)/.1)
        sh=shot('hero',z,.5+.048*q+.023*(1-u)**2,.5-.18*q-.048*(1-u)**2-.057*ss((u-.916)/.084),-.066*q-.011*(1-u)+.04*u**7)
        x,y=sh(.556,.213)
        glow(x,y,.66,.236,red,.469*exp(-1.05*d),-.36)
        for fx,fy in ((.152,.183),(.71,.796),(.695,.442)):
            x,y=sh(fx,fy)
            glow(x,y,.56,.246,cyan,.51+.3*cos(d*4.1+fx*11),-.31)
        shatter(X,.47,.79*exp(-1.06*d))
        # Foreground hand-painted light trails orbit the subject
        for i in range(3):
            r=2.65+.31*i+.11*sin(d*1.74+i)
            ring(X,.5,r,(acid,cyan,violet)[i],.93-i*.17,-.453+.103*sin(d*.72+i*.74),.376-i*.013,.011 if i==1 else .023,.138,.391+.018*i,turn=(d*(.121+i*.023)+i*.387)%1)
        dust(d,245,.76,.066)
        blast(d*.38,X,.476,1.,415,.933)
        if d>4:blast((d-4)*.45,.58,.85,1.56,123,.75)
        post[0]=.142*pulse(d,4.3)+.027*pulse(d-4,4)+.141*u**21
        post[1]=.00046+.007*exp(-3*d)+.0011*pulse(d-4,4)
        post[2]=1.+.566*pulse(d,6)+.12*pulse(d-4)+.049*pulse(d-6)
        shake=.019*pulse(d,2.62)+.004*pulse(d-4,2.7)
        if d>7.25:wipe((b-55.81)*1.54,1)
    elif b<56:
        block(ink)
        draw(x=X,y=.5,w=.155,h=.155,a=-.196,style=17,col=acid)
        post[3]=.43
    # E. End lockup
    else:
        d=b-56;u=d/8
        sh=shot('tag',1.016+.152*pulse(d,4)+.043*u,.503+.01*u,.496-.011*u,-.007*exp(-d))
        if 4.<=d<4.92:
            shot('wink',1.016+.152*pulse(d,4)+.043*u,.503+.01*u,.496-.011*u,-.007*exp(-d),style=21)
        dust(d,92,.45,.026)
        x=.442-.02*u
        y=.478
        z=.779+.15*pulse(d,4)+.034*u
        draw('logo',x,y,z,op=1.,style=4,par=(ease((d+.04)/.92),-1.+(d-2.15)*1.12))
        a=ss((d-.46)/.49);shift=.061*(1-a)
        draw('id',x-.153-shift,.252,.304,a=-.035,op=a,col=white,slant=-.172)
        draw('en',x+.169+shift,.243,.247,a=-.035,op=a,col=acid)
        block(acid,a,x+.019,.247,.005,.042,.26)
        draw('title',x,.699+shift,.314,a=-.014,op=a,col=acid)
        draw('fan',x,.807,.267,op=ss((d-1)/.72)*.85)
        if d<1:blast(d*.92,x,.481,.79,170,(1.-d)*.96,True)
        # tiny edge gleam passes over the hat, then CRT shutter
        xx,yy=sh(.758,.329)
        glow(xx,yy,.276,.227,white,.86*spark(d-4.14,.21),-.286)
        glow(xx,yy,.391,.117,acid,.64*spark(d-4.14,.21),-.286)
        post[0]=.087*pulse(d,5)
        post[1]=.0003+.005*pulse(d,5)
        post[3]=.56*pulse(d,5)+.37*spark(d-6.77,.123)
        if d>6.66:
            s=ss((d-6.66)/.687)
            block(ink,1,X,-.51+.51*s,R,1.)
            block(ink,1,X,1.51-.51*s,R,1.)
            beam(X,.5,R,.019,acid,spark(d-7.22,.133))
            post[2]=1.-ss((d-7.23)/.43)

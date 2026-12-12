#version 330
// One compositing pass, using screen units with height 1 and origin in the upper left.
uniform sampler2D art;
uniform vec4 region;
uniform vec4 tint;
uniform vec4 param;
uniform vec4 more;
uniform int mode;
uniform float beat;
in vec2 uv;
out vec4 outc;
const vec3 lime=vec3(.82,1.,.015), ink=vec3(.026,.016,.067), purple=vec3(.43,.08,1.), blue=vec3(.05,.94,1.);
const float PI=3.14159265;
float hash(vec2 p){
 vec3 p3=fract(p.xyx*vec3(.1031,.1030,.0973));
 p3+=dot(p3,p3.yzx+33.33);
 return fract((p3.x+p3.y)*p3.z);
}
float ns(vec2 p){
 vec2 f=fract(p); vec2 b=floor(p);
 f=f*f*(3.-2.*f);
 return mix(mix(hash(b),hash(b+vec2(1,0)),f.x),mix(hash(b+vec2(0,1)),hash(b+1.),f.x),f.y);
}
float grit(vec2 p){return .53*ns(p*7.)+.24*ns(p*16.)+.13*ns(p*36.)+.065*ns(p*105.)+.035*hash(floor(p*538.));}
float dots(vec2 p,float sz){p*=mat2(.8,.6,-.6,.8)*sz;return length(fract(p)-.5);}
float sat(float a){return clamp(a,0.,1.);}
float band(float x,float a,float s){return 1.-smoothstep(a-s,a+s,abs(x));}
float edge(float a,float v,float w){return 1.-smoothstep(v-w,v+w,a);}
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
vec3 city(vec2 p){
 p.x=1.-abs(mod(p.x,2.)-1.);
 return textureLod(art,vec2(p.x,clamp(p.y,.0,1.)),.38).rgb;
}
float splat(vec2 p,float r,float strength){
 float a=atan(p.y,p.x);
 float w=grit(p*1.5);
 float spoke=ns(vec2(a*16.,2.13));
 float field=length(p)*(1.17-.52*w)-.14*pow(spoke,7.)-strength*(w-.48)-.03*hash(floor(p*1100.));
 float drips=ns(vec2(p.x*112.,p.y*2.));
 field-=.2*pow(drips,5.)*sat(p.y*4.);
 return 1.-smoothstep(r-.014,r+.004,field);
}
void main(){
 vec2 p=uv, c=(p-.5)*vec2(1.77778,1.);
 float t=beat*.4;
 vec4 o=vec4(1.);
 if(mode<6){
    o=texture(art,region.xy+p*region.zw);
    if(mode==1)o.rgb=vec3(1.);
    if(mode==2){float br=dot(o.rgb,vec3(.245,.67,.085));o.rgb=mix(ink,lime,smoothstep(.29,.34,br));o.rgb=mix(o.rgb,vec3(.83,.92,1.),smoothstep(.79,.83,br));}
    if(mode==3){ // motion comic color separation
        float br=dot(o.rgb,vec3(.26,.61,.13));
        float m=step(.57-br*.6,dots(gl_FragCoord.xy,.117));
        o.rgb=mix(ink,vec3(.77,.55,1.),sat(br*1.23-.2+m*.33));
    }
    if(mode==4){ // ink wipe for the title
        float d=uv.x+.16*uv.y+(grit(p*vec2(1.,4.))-.52)*.36;
        o.a*=edge(d,param.x*1.48-.17,.021);
        float spec=band(uv.x+.24*uv.y-param.y,.024,.088);
        o.rgb+=spec*.36;
    }
    if(mode==5){o.a*=sat(param.x-uv.y*param.x);}
 }else if(mode==6){o=vec4(1.);}
 else if(mode==7){ // glitter flare with anamorphic streak
    vec2 d=abs(p-.5);
    o.a=exp(-length(d)*9.)*.52+exp(-d.x*7.-d.y*108.)+exp(-d.y*25.-d.x*220.);
    o.a*=band(d.x,.42,.08)*band(d.y,.42,.08);
 }else if(mode==8){ // electronic shockwave and ticks
    vec2 v=(p-.5)*2.;float r=length(v);float a=atan(v.y,v.x);float k=a*11.+t*8.;
    float j=fract(a/6.283185*72.+t*.11);
    float sound=.5+.26*cos(k*1.64)+.11*sin(5.*k)+.1*sin(k*.4)+.23*hash(floor(vec2(a*11.45,beat*3.)));
    float spectrum=step(.4,j)*band(r-.749,.011+abs(sound)*param.x,.006);
    float rim=band(r-.91,.004,.003)*step(.37,fract(a*.4775+t*.16));
    float wire=band(r-.577,.004,.005);
    o.a=sat(spectrum*.92+rim+.69*wire+exp(-abs(r-.58)*20.)*.16);
 }else if(mode==9){ // neon line and soft halo
    float d=abs(p.y-.5);float k=pow(sin(p.x*PI),.73);
    o.a=k*(exp(-d*9.)*.55+exp(-d*51.));
 }else if(mode==10){ // press-printed ground
    float g=grit(c*vec2(1.1,2.2)); float h=dots(c,92.);
    float sl=c.y+c.x*.24+.095*(g-.5);
    float strip=band(sl+.035,.29,.006); float dd=smoothstep(.05,.49,abs(sl));
    vec3 paper=mix(vec3(.40,.025,.86),purple,g)*(.86+g*.41);
    o.rgb=mix(ink,paper,strip)*(.85+.19*g);
    o.rgb*=1.-.5*step(.47-.25*dd,h)*(.26+dd);
    float score=band(abs(sl)-.319,.006,.002);
    o.rgb=mix(o.rgb,lime,score);
    o.rgb=mix(o.rgb,vec3(.95),band(abs(sl)-.345,.0018,.001)*step(.42,fract(c.x*7.+t)));
 }else if(mode==11){ // racing camera above reflective asphalt
    float ground=param.y;
    float h=(p.y-ground);
    float a=param.x;
    float x=c.x*.49-a*.16;
    float y=(p.y-.055)*1.38;
    vec3 bg=city(vec2(x,y));
    vec3 b2=city(vec2(x+.004,y));
    vec3 b3=city(vec2(x-.004,y));
    vec3 rgb=(bg+b2+b3)*.28+vec3(.018,0.,.056);
    rgb+=vec3(.024,.1,.16)*exp(-abs(h)*8.);
    // buildings passing at two depths
    float railh=h+.045;
    float railX=c.x-1.66*a;
    float poles=band(fract(railX*.55)-.5,.035,.009);
    float oc=band(railh,.053,.001)+band(railh+.11,.008,.002)+poles*band(railh+.065,.068,.003);
    rgb=mix(rgb,ink,sat(oc)*.93);
    rgb+=blue*(.61*band(railh+.104,.0014,.001)+.27*exp(-120.*abs(railh+.104)));
    rgb+=purple*band(railh+.047,.004,.003);
    rgb+=vec3(.98,.21,.8)*exp(-abs(railh+.024)*43.)*band(fract(railX*.69)-.5,.21,.077);
    rgb+=blue*pow(max(0.,cos(railX*7.3)),10.)*exp(-abs(railh+.014)*108.);
    if(h>0.){
        float z=.115/(h+.047);
        float xx=c.x*z-3.29*a;
        float k=hash(floor(vec2(xx*3.4,z*87.)));
        float rip=ns(vec2(xx*2.2,z*193.));
        vec3 ref=city(vec2(x+.012*rip,.96-1.55*h+.14*rip));
        rgb=ink+.51*ref*(.33+.8*k)+.135*purple*rip;
        rgb+=vec3(.65,.2,1.)*exp(-abs(h-.023)*151.);
        rgb+=blue*band(h-.027,.002,.001)*.73;
        rgb+=lime*band(h-.189,.009,.002)*smoothstep(.03,.13,fract(xx*.5))*.69;
        rgb+=mix(blue,purple,rip)*band(h-.243,.005,.002)*.55;
        rgb+=vec3(.1,.15,.17)*band(fract(xx*1.75)-.5,.008,.003)*.29;
    }
    float power=pow(max(0.,cos(a*4.1)),9.);
    o.rgb=rgb+power*vec3(.04,.056,.09);
 }else if(mode==12){ // near-field overpass supports
    float d=abs(fract((c.x-.17*p.y-4.3*param.x)/3.5)-.5)*3.5;
    o.rgb=ink+blue*.39*exp(-abs(d-.094)*99.);
    o.a=band(d,.122,.044)*.95;
 }else if(mode==13){ // hand painted ring motive
    vec2 q=(p-.5)*2.;
    float a=atan(q.y,q.x);float r=length(q);
    float n=grit(q*2.)-.5;
    float prog=fract(a*.1591549+.5-param.x);
    float width=param.y*(.47+sin(prog*PI)*.53);
    float frag=hash(floor(q*700.));
    float dr=r-.76+n*param.z+.014*(frag-.5);
    float f=band(dr,width,.009);
    float chips=band(dr-.1,.007,.005)*step(.43,n+.52);
    float tail=1.-smoothstep(param.w-.03,param.w,prog);
    o.a=sat(f+chips)*tail;
 }else if(mode==14){ // radial streak bundles
    vec2 q=c-vec2(param.x,param.y);float r=length(q);float a=atan(q.y,q.x);
    float s=a*39.; float j=floor(s);
    float k=hash(vec2(j,2.48));
    float w=fract(k*53.-beat*.83);
    float m=band(fract(s)-.5,.012+.19*k*k*k,.035);
    o.a=m*smoothstep(.19+.31*w,.76,r)*(.08+.8*pow(k,3.));
 }else if(mode==15){ // paint ellipse, thumbprint halftone
    float noise=hash(floor(c*960.));
    float m=splat(c-param.yz,param.x,.41);
    o.rgb*=.92+.065*noise+.05*ns(60.*c)-.087*step(.39,dots(c,94.));
    o.a=m;
 }else if(mode==16){ // paint thrown on glass
    float k=hash(floor(vec2(c.x*28.,1.)));
    float dx=fract(c.x*28.);
    float w=ns(vec2(c.y*37.,0.));
    float v=p.x+p.y*.21+(w-.48)*.15+.18*(grit(c*3.)-.5);
    float tip=param.x*1.65-.24;
    o.a=band(v-tip,param.y*(.7+.28*w),.009);
    o.rgb*=.86+.18*hash(floor(c*680.));
 }else if(mode==17){ // spray-painted smile tag
    vec2 q=(p-.5)*2.35;
    float g=grit(q*2.5);
    float speck=hash(floor(q*371.));
    float d=.06*(g-.5)+.042*(speck-.55);
    float eye=length(vec2((abs(q.x)-.29)*1.8,q.y+.235))-.205;
    float grin=max(abs(length(q+vec2(0,.166))-.671)-.061,-q.y+.04);
    float ring=abs(length(q)-.92)-.071;
    float r=min(ring,min(eye,grin));
    float drip=band(q.x-.275,.036,.019)*band(q.y-.64,.33,.013);
    o.a=sat(1.-smoothstep(-.007,.013,r+d)+drip+.6*step(.963,speck)*band(r,.061,.041));
 }else if(mode==18){ // orbital field
    vec2 q=c-vec2(0.,.01);
    float a=atan(q.y,q.x);
    float r=length(q);
    float depth=1./max(.04,r);
    float x=fract(a*7.64-beat*.058);
    float z=fract(depth*.48+beat*.29);
    float glow=exp(-abs(r-.28)*7.);
    float wire=band(x-.5,.016,.012)+band(z-.5,.016,.012);
    vec3 col=ink+glow*.19*purple+purple*.29*wire*smoothstep(.08,.63,r);
    col+=mix(purple,blue,.43)*pow(max(0.,1.-4.*abs(x-.5)),3.)*pow(z,5.)*glow*.49;
    o.rgb=col;
 }else if(mode==19){ // photo-print strip
    float a=abs(c.y-c.x*param.x);
    o.rgb=ink;
    if(a<param.y)discard;
    o.rgb+=lime*band(a-param.y,.005,.003);
    o.rgb+=purple*band(a-param.y-.016,.004,.002);
 }else if(mode==20){
    float a=hash(floor(vec2(p.x*45.,.0)));
    o.a=band(p.y-.5,.06+.27*abs(sin(a*46.+beat*3.)),.015)*step(.27,fract(p.x*45.));
 }else if(mode==21){
    o=texture(art,region.xy+p*region.zw);
    vec2 q=rot(.39)*((uv-vec2(.74,.335))*vec2(1.77778,1.));
    o.a*=edge(length(q*vec2(1.,1.3)),.061,.016);
 }
 outc=o*tint;
}

#version 330
uniform sampler2D art;
uniform vec4 post; // zoom blur, chromatic shift, intensity, glitch
uniform vec2 origin;
uniform vec2 shake;
uniform float frame;
in vec2 uv;
out vec4 outc;
float hash(vec2 p){
 vec3 p3=fract(p.xyx*vec3(.1031,.1030,.0973));p3+=dot(p3,p3.yzx+33.33);
 return fract((p3.x+p3.y)*p3.z);
}
void main(){
 vec2 q=(uv-.5)*.991+.5+shake;
 float g=hash(vec2(floor(uv.y*28.),frame));
 float jump=post.w*(step(.70,g)*(g-.86)*.43+.015*(hash(vec2(frame,floor(uv.y*157.)))-.5));
 q.x+=jump;
 vec2 dir=q-origin;
 vec2 split=vec2(post.y*(.32+length(dir))+.32*jump,0.);
 vec3 rgb=textureLod(art,q,0.).rgb;
 rgb.r=textureLod(art,q+split,0.).r;
 rgb.b=textureLod(art,q-split,0.).b;
 if(post.x>.0001){
    vec3 m=vec3(0.);
    for(int k=0;k<8;k++){
      float l=float(k)/7.;
      m+=textureLod(art,q-dir*l*post.x,0.).rgb;
    }
    rgb=mix(rgb,m/8.,min(.95,post.x*6.+.22));
 }
 vec3 bloom=textureLod(art,q,3.25).rgb*.44+textureLod(art,q,5.8).rgb*.56;
 rgb+=max(vec3(0.),bloom-.33)*.17;
 vec2 v=(uv-.5)*vec2(1.,.88);
 float grain=hash(gl_FragCoord.xy+frame)-.5;
 rgb=rgb*(1.035-.27*dot(v,v));
 rgb=1.043*(rgb-.17)+.17;
 rgb+=.018*grain;
 rgb+=vec3(.006,.003,.013);
 rgb*=post.z;
 outc=vec4(rgb,1.);
}

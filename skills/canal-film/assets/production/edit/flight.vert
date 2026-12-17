// Camera-facing motes and curved two-sided petals in perspective.
out vec2 plane;
out vec3 space;
flat out vec3 tint;
flat out vec4 aData;
uniform vec4 air;
uniform vec4 lens;
void main(){
 float id=float(gl_InstanceID);
 vec3 r=hash32(vec2(id,13.41+air.w)),r2=hash32(vec2(id,53.197+air.w));
 vec3 r3=hash32(vec2(id,98.24+air.w));
 float tm=(fr/25.-air.x);
 vec2 q=vec2(float(gl_VertexID&1),float((gl_VertexID>>1)&1))*2.-1.;
 float t=tm+r.z;
 vec2 base=r.xy;
 float z=1.13+3.37*r2.x;
 vec2 drift=vec2(air.y,air.z)+.201*(r2.yz-.5);
 vec2 centre=(base-.5)*vec2(2.46,1.56);
 centre+=drift*(tm-.39)/z+vec2(.024*sin(3.19*t),.027*cos(t*2.97));
 float sz=(.0013+.0056*pow(r3.z,4.1))/z;
 float fade=.14+.65*r3.x;
 if(mode==1){
    // In a gust the petals tumble along their longer axis and advance at different distances.
    float near=gl_InstanceID<9?1.:0.;
    z=mix(1.86+3.81*r2.x,.671+.673*r2.x,near)-tm*.182;
    vec3 driftW=vec3(-.377+.174*r2.y,.382+.216*r2.z,-.182);
    vec3 center=vec3((base-.5)*vec2(2.22,1.48)*(z+tm*.182),z);
    center.x+=.126*cos(t*3.8+id*2.71)+.047*sin(t*9.3+id);
    center.y+=.057*cos(t*5.3+id*4.41);
    center.xy+=(tm-.426)*driftW.xy;
    int j=gl_VertexID/6;int tri=gl_VertexID%6;
    int cx=tri==1||tri==4||tri==5?1:0;
    int cy=tri==2||tri==3||tri==5?1:0;
    q=vec2(float(j%12+cx),float(j/12+cy))/6.-1.;
    vec2 pp=q;
    float wav=sin(q.y*2.821+.319*id);
    vec3 pt=vec3(pp.x*.742,pp.y,.242*pp.x*pp.x+.133*wav+.145*pp.y*pp.y-.097*pp.y*pp.x);
    pt.yz=rot(pt.yz,t*5.14+2.*r2.x+2.13*id);
    pt.xz=rot(pt.xz,t*3.12+id*.72+1.42);
    pt.xy=rot(pt.xy,t*2.7+r3.y*TAU);
    float size=(.013+.0143*r3.z);
    if(gl_InstanceID==0) {center=vec3(-.29-tm*.72,-.383+.985*tm,.902-.13*tm);size=.031;}
    if(gl_InstanceID==1) {center=vec3(.991-.873*tm,-.565+.797*tm,1.036-.15*tm);size=.028;}
    space=center+pt*size;
    plane=q;
    gl_Position=vec4(space.xy*vec2(2./AR,2.),0.,space.z);
    tint=mix(vec3(.944,.487,.527),vec3(1.,.902,.823),r3.y);
    aData=vec4(fade,z,r2.z,id);
    return;
 }
 if(mode==2){
    centre.x*=.85;
    centre.y-=.142*tm*tm;
    sz*=1.15;
    fade*=.791+.29*sin(15.53*t);
 }
 if(mode==3){
    centre.x*=.52;centre.y*=.82;
    sz*=1.13;
    fade*=s(.66,.97,sin(tm*14.2+id*4.15));
 }
 float blur=abs(z-2.246)*.00261;
 sz+=blur;
 plane=q;
 space=vec3(centre,0.);
 tint=vec3(.981,.783,.433);
 aData=vec4(fade,z,sz,r2.x);
 gl_Position=vec4((centre+sz*q)*vec2(2./AR,2.),0.,1.);
}

// Low, quick beats, followed by a banking glide. The bird moves along -X.
// Parametric swept wings rotate at shoulder and wrist. The penultimate span forms the long primaries.
out float depthSky;
uniform vec2 res;
uniform float fr;
const float TAU=6.28318530718;
vec2 rot(vec2 p,float a){return mat2(cos(a),sin(a),-sin(a),cos(a))*p;}
vec3 wing(float k,float v,float side,float a,float turn){
 float start=.61,hand=.39;
 float bend=.79*sin(a-.92)*turn;
 float flex=.93*sin(a)*turn-.18;
 float wrist=max(k-start,0.)/hand;
 float up=sin(flex)*min(k,start)+hand*sin(bend)*wrist;
 float wingZ=cos(flex)*min(k,start)+hand*cos(bend)*wrist;
 float span=.059+wingZ;
 float sweep=-.106+.134*k+.381*pow(k,2.59)+.13*pow(wrist,2.)*max(0.,sin(a))+.06*wrist;
 float chord=(.342-.166*k+.075*sin(3.14159*k))*(1.-wrist);
 float x=sweep+chord*(v-.52);
 float y=-up+.071*(v-.54)*k;
 return vec3(x,y,span*side);
}
void main(){
 int index=gl_InstanceID;
 float n=float(index);
 float t=(fr-707.)/25.;
 vec3 offsets[5]=vec3[5](vec3(-.021,.009,.034),vec3(.053,-.037,.023),vec3(.112,.029,.028),vec3(.153,-.058,.016),vec3(.239,-.021,.019));
 vec3 warp=offsets[index];
 float phase=t*(6.3+.63*sin(n*6.))*TAU+n*7.71;
 float glide=1.-.914*smoothstep(.27,.76,cos(t*5.13+n*3.));
 float bank=.41+.48*cos(t*3.13+n*2.31)+.182*sin(phase*.31);
 float speed=.501+.013*n;
 float x=1.041+warp.x-t*speed;
 float y=.167+warp.y+.029*cos(t*3.7+n*1.14)+.028*sin(t*5.1+n*.03)+.0017*glide*sin(phase);
 int id=gl_VertexID;int tri=id%6;
 int cx=tri==1||tri==4||tri==5?1:0;
 int cy=tri==2||tri==3||tri==5?1:0;
 vec3 p=vec3(0.);
 if(id<192){
    float side=id<96?1.:-1.;
    float k=float((id/6)%16+cx)/16.;
    p=wing(k,float(cy),side,phase,glide);
 }else if(id<204){
    vec2 verts[12]=vec2[12](vec2(-.514,-.002),vec2(-.29,-.097),vec2(-.24,.067),vec2(-.29,-.097),vec2(-.24,.067),vec2(.239,.051),vec2(-.29,-.097),vec2(.239,.051),vec2(.134,-.071),vec2(.134,-.071),vec2(.239,.051),vec2(.456,.005));
    p=vec3(verts[id-192],0.);
 }else{
    float side=id<207?1.:-1.;int k=id%3;
    if(k==0)p=vec3(.183,.0,-.041*side);
    if(k==1)p=vec3(.264,.012,.074*side);
    if(k==2)p=vec3(.718,.049,.235*side);
 }
 p.yz=rot(p.yz,bank);
 p.xz=rot(p.xz,.463+.303*sin(t*3.114+n));
 p.xy=rot(p.xy,.186*cos(t*4.93+1.71*n));
 vec2 point=vec2(x,y)+vec2(res.y/res.x,1.)*warp.z*p.xy;
 depthSky=.432+.071*n;
 gl_Position=vec4(point*2.-1.,0.,1.);
}

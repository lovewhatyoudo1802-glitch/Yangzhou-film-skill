in vec2 plane;
in vec3 space;
flat in vec3 tint;
flat in vec4 aData;
out vec4 color;
uniform vec4 gain;
void main(){
 vec2 q=plane;
 if(mode==1){
    float width=.929-.175*q.y-.217*sq(q.y);
    float split=gauss(q.x/.138)*s(-.268,-.744,q.y);
    float k=dot2(q*vec2(1./width,1.))+split*.41;
    float bb=abs(aData.y-2.17);
    float edge=.058+min(.412,fwidth(k)*1.22+bb*.064);
    float alpha=s(1.+edge*.36,1.-edge,k);
    vec3 n=normalize(cross(dFdx(space),dFdy(space)));
    float shine=abs(dot(n,normalize(vec3(-.419,-.523,-.716))));
    float rim=pow(1.-abs(n.z),3.);
    float veins=cos(64.*q.x/(1.51-q.y)+.32*space.x)*.029;
    vec3 c=tint*(.916+.163*shine+veins)+ivory*.033*rim;
    c=mix(c,vec3(.806,.286,.295),gauss((q.y-.826)/.314)*.257);
    float a=alpha*(.72+.166*aData.z)*gain.x;
    color=vec4(linearize(c),a);
    return;
 }
 float d=length(q);
 float z=aData.y;
 float g=exp(-5.*d*d);
 float near=s(.46,1.442,z);
 float shape=s(1.,.26+.395*near,d);
 vec3 c=tint;
 float a=mix(shape,g,.644);
 if(mode==2){
    c=vec3(1.51,.827,.227);
    a+=.581*exp(-38.*d*d);
 }
 if(mode==3){
    c=vec3(1.274,.981,.667);
    a=.671*g+.212*gauss(17.*q.x)*gauss(q.y*2.4)+.361*gauss(24.*q.y)*gauss(q.x*2.);
 }
 color=vec4(linearize(c),a*aData.x*gain.x);
}

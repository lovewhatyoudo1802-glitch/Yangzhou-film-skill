layout(location=0) in vec2 grid;
out vec2 tc;
out vec2 mv;
out float lift;
out float turn;
void main(){
 vec2 st=grid;
 float side=mode<0?-1.:1.;
 if(scene==WANG)st.x*=1.37;
 if(scene==DOOR||scene==SILK||scene==STEAM||scene==SHELL){
    st.x=crop.x+(grid.x-(side<0.?1.:0.))*(side<0.?crop.x:1.-crop.x);
    if(scene==SHELL){
       float dd=textureLod(splitMap,vec2(.5,st.y),0.).r-crop.x;
       st.x+=dd*(1.-abs(st.x-.5)*2.);
    }
 }
 tc=st;
 bool rel=rig.w>.0001;
 float z=rel?textureLod(zmap,st,1.39).r:.5;
 lift=z;
 vec2 p=(st-crop.xy)/vec2(1.,crop.w);float ang=0.;
 float D=1.-rig.w*(z-.5);
 float dep=D;
 vec2 xy=p*D;
 if(scene==LEDGE&&knobs.z>0.)xy=rot(p*vec2(AR,1.),knobs.x)/vec2(AR,1.);
 if(scene==CANOPY){
    // Re-orient the photographic survey of the five roofs about the centre pavilion.
    float pulse=s(.311,1.,u);
    float angle=-.858+.0987*pulse;
    xy=rot(p*vec2(AR,1.),angle)/vec2(AR,1.);
 }
 if(scene==DOOR){
    float a=s(13.53+(side<0.?0.:.54),33.21,fr);
    ang=1.63*a;
    float centre=side*.549;
    float dis=p.x-centre;
    xy.x=(centre+dis*cos(ang))*D;
    dep+=abs(dis)*sin(ang)*.827;
 }
 if(scene==SILK){
    float dist=abs(p.x);
    float t=clamp((fr-586.8)/21.83,0.,1.);
    float outspread=pow(t,9.95);
    float pull=.052*t*t+.308*outspread;
    pull*=1.+.129*sin(st.y*3.83+t*1.95);
    xy.x+=side*D*(pull*(1.-dist*1.23)+.0038*t*sin(54.*dist-st.y*4.+t*4.));
    dep+=.041*sin(31.*dist+st.y*1.6-2.*u)*t;
    ang=t*.683;
 }
 if(scene==SHELL){
    float t=s(409.,418.6,fr);
    float w=(.055+.029*(1.-st.y))*t*t;
    xy.x+=side*w*D;
    dep+=t*.074*abs(p.x);
    ang=t;
 }
 if(scene==STEAM){
    float d=s(362.,378.3,fr);
    xy.x+=side*.112*d*d;
    ang=d*.36;
 }
 if(scene==TASSEL){
    float fg=s(.38,.73,z);
    float a=.0178*sin(.724+5.21*u)*exp(-1.26*u);
    vec2 pivot=vec2(0.,-crop.y/crop.w);
    vec2 local=p-pivot;
    xy+=D*fg*(vec2(rot(local*vec2(AR,1.),a)/vec2(AR,1.))-local);
 }
 if(scene==PAGE||scene==CITRUS||scene==ZHOU||scene==WANG){
    dep+=p.y*knobs.x+p.x*knobs.y+.00056*cos(st.x*48.);
 }
 turn=ang;
 vec2 par=rig.yz*(dep-1.);
 float dz=dep-rig.x;
 vec2 ndc=(xy+par)*(1.-rig.x)/(dz*crop.z);
 mv=ndc+.5;
 gl_Position=vec4(ndc*2.*dz,(dep-1.)*.39,dz);
}

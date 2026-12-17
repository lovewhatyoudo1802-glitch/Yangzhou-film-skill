// The static surface of the real lake is extended with animated capillary normals.
vec3 lake(vec3 c,vec2 q,vec2 st){
 float x=st.x-.493;
 float y=st.y-.571;
 float r=abs(x);
 float entrance=s(.033,.018,r);
 float mask=s(.024,.091,y+.009*entrance-.06*s(.199,.398,r))*s(.423,.222,r);
 float edge=(s(.019,.029,abs(x-.013))+.32*s(.053,.087,r));
 float passing=s(.037,.064,abs(x+.052))*s(.029,.047,abs(x-.015));
 mask*=mix(passing,1.,s(.044,.093,y));
 if(mask<.001)return c;
 float z=.215/(.167+y);
 vec2 p=vec2(x*85.*z,33.*z);
 float lod=clamp(log2(z*62.*crop.z*512./(18.*res.x)),0.,3.7);
 vec3 a=swell(p,lod)+.47*swell(rot(p*1.772,.39)+1.183,lod+.69)+.174*swell(p*3.89+vec2(3.,11.),lod+1.77);
 vec3 b=textureLod(rawTex,q+a.xy*vec2(.00066,.00278)*(.55+.76*y),0.).rgb;
 b*=.973+.042*clamp(a.g,-1.32,1.77);
 float l=pow(s(1.28,2.47,a.y+.31*a.x),1.12);
 b+=vec3(.637,.377,.101)*l*(.15+.83*gauss((x-.253)/.127));
 return mix(c,b,.81*mask);
}
vec3 glass(vec3 c,vec2 q,vec2 st){
 // Constrain water and passing shadows to the cold side of the window.
 float pane=s(.041,.055,abs(st.x-.492))*s(.837,.804,st.y);
 if(st.x<.432)pane*=s(.778,.61,st.y)+s(.247,.22,st.x);
 if(st.x>.528)pane*=max(s(.806,.709,st.y),s(.574,.62,st.x));
 pane=saturate(pane);
 if(pane<.002)return c;
 float tt=(fr-488.)/25.;
 vec3 v=c;
 float gliss=s(.042,.281,tt)*s(1.96,1.58,tt);
 float passer=st.x+.057*st.y;
 for(int j=0;j<3;j++){
    float g=float(j);
    float loc=1.246-g*.452-(tt+.131*tt*tt)*.692;
    v*=1.-.227*gauss((passer-loc)/.081)*gliss;
    v+=mix(ivory,vec3(.48,.775,.89),s(.26,.71,st.x))*.051*gauss((passer-loc-.086)/.024)*gliss;
 }
 // Droplets act as thick little lenses on the glass. Each leaves a narrowing wake.
 for(int j=0;j<49;j++){
    float g=float(j);vec3 r=hash32(vec2(g,9.87));vec3 r2=hash32(vec2(g,73.42));
    float R=.0019+.0051*pow(r.z,2.);
    float goal=.173+1.352*(.161+.83*pow(r2.z,3.));
    float slide=s(goal,goal+.48*r.x+.291,tt);
    float y=r.y*.765+(.018+.196*r.z)*slide+.054*r.z*tt;
    float x=r.x;
    if(j==0){x=.716;y=.134+.265*s(.022,.767,tt)+.064*tt+.138*s(.952,1.546,tt);R=.00873;}
    if(j==1){x=.332;y=.126+.106*tt+.21*s(.587,1.33,tt);R=.0063;}
    float dx=st.x-x+.00127*sin(st.y*87.+r2.x*11.)+.00082*sin(st.y*31.+r.y*18.);
    if(abs(dx)>R*1.59)continue;
    vec2 d=vec2(dx*AR,st.y-y);
    float e0=s(-.211,-.021,d.y)*s(.002,-.013,d.y);
    float trace=e0*gauss(dx/(R*.102))*s(.183,-.058,y-st.y);
    v=mix(v,v*.79+.119*ivory,.77*trace);
    float h=s(.0,-.012,d.y);
    d.y*=.893-.33*h;
    float oval=length(d)/R;
    if(oval>1.35)continue;
    vec2 grad=d/R;
    float z=sqrt(max(0.,1.-oval*oval));
    vec3 w=textureLod(rawTex,q-.026*grad,1.32).rgb;
    w*=.623+.241*z;
    w+=ivory*.514*gauss(length(grad-vec2(.061,.601))/.56);
    w+=ivory*1.517*gauss(length(grad-vec2(-.311,-.47))/.161);
    w+=vec3(.296,.41,.49)*.12*pow(1.-z,2.);
    v=mix(v,w,s(1.123,.781,oval)*.88);
 }
 return mix(c,v,pane);
}
vec3 city(vec3 c,vec2 st){
 if(scene==WEN){
    float x=st.x-.5;
    float center=.839-.183*x*x;
    for(int j=0;j<7;j++){
        float h=float(j);
        bool red=j<4;
        float curve=center+(red?.028:.04)+.0061*h;
        float x0=-.864+mod(u*1.412+.632*h,1.851);
        float tx=(red?x:-x)-x0;
        float halo=s(.052,-.016,tx)*s(-.539,-.057,tx);
        float e=st.y-curve;
        float thick=.00143+.00053*sin(h*2.7);
        float streak=gauss(e/thick);
        float flare=gauss((e-.025)/.034);
        vec3 col=red?vec3(1.,.097,.021):vec3(.929,.778,.612);
        c+=col*halo*(.823*streak+.123*gauss(e/.008)+.056*flare*noise(st*vec2(104.,317.)));
    }
 }
 if(scene==AVENUE){
    float f=gauss((st.y-.95+u*.632)/.14);
    c+=vec3(.275,.113,.014)*f*gauss((st.x-.5)/.052);
 }
 if(scene==NIGHT){
    float y=st.y-.316;
    float f=gauss((y-.13+.127*u)/.064);
    c+=vec3(.284,.109,.026)*f*gauss((st.x-.573)/.024);
 }
 return c;
}

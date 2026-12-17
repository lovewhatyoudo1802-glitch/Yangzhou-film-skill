// practicals, water, lacquer and veils of vapour. The negative holds the world UVs in a second pass.
vec3 vapour(vec3 c, vec2 p,float t, float level,vec3 hue){
 if(p.y<-.17||abs(p.x)>1.12)return c;
 float density=0.;
 for(int j=0;j<4;j++){
    float h=float(j);
    float v=t*(.361+.061*h);
    vec2 g=vec2(p.x,p.y-v);
    float angle=noise(vec2(p.y*5.-v,.69+h)+3.4)*2.-1.;
    float gust=.118*angle+.108*sin(h*4.+.96*t+.754*p.y);
    g.x+=gust*max(p.y,.0);
    vec2 q=g*vec2(8.,4.)+vec2(18.43,4.15)*h;
    q.x+=2.59*noise(q.yx*.808+vec2(h*.21,v));
    q.y+=2.26*noise(q*.659+11.51);
    float curl=fbm(q*1.148);
    float k=fbm(q*.64+curl*1.992+vec2(.27*v,h*3.41));
    float stream=g.x+.12-.078*h+(.22+.13*p.y)*(k-.5);
    float body=.046+.149*max(p.y,0.);
    density+=s(.282,.767,curl)*gauss(stream/body)*(.273+.87*k);
 }
 float fade=s(-.087,.16,p.y)*s(1.21,.44,p.y);
 float extinction=1.-exp(-density*level*fade);
 return mix(c,hue,extinction);
}
vec3 smallDrop(vec3 c,vec2 d,float r,vec3 tint,vec3 key){
 if(dot2(d)>r*r*1.35)return c;
 vec2 o=d/r;
 float h=dot2(o);float z=sqrt(max(.0,1.-h));
 vec3 n=vec3(o,z);
 float line=pow(saturate(1.-z),.74);
 float speck=pow(max(dot(n,normalize(vec3(-.43,-.53,.772))),0.),47.);
 float catchlight=pow(max(dot(n,normalize(vec3(.23,.70,.63))),0.),6.);
 vec3 m=tint*(.246+.736*line)+key*(speck*1.372+.69*catchlight);
 return mix(c,m,s(1.076,.751,h));
}
vec3 infusion(vec3 c,vec2 st){
 float sec=(fr-346.)/25.;
 float u0=s(345.02,349.,fr);
 float end=s(375.2,372.6,fr);
 float impact=.679;
 float x=st.x-.5;float y=st.y;
 float cent=y*.592;
 float speed=1.262*sec;
 vec2 p=(st-vec2(.5,impact))*vec2(AR,1.);
 float r=length(vec2(p.x,p.y*7.63));
 float rnd=fbm(st*vec2(181.,121.)-vec2(.86,6.11)*sec);
 if(abs(p.y)<.041&&r<.373){
    float osc=sin(147.*r-27.*sec+.37*sin(p.x*17.+sec*4.));
    float g=gauss((r-.058)/.123);
    float chop=sin(181.*r-39.*sec+.35)*g*.68+osc*.42;
    float shimmer=max(.0,.5+chop)*(.60+.76*rnd);
    float l=pow(max(0.,chop),4.);
    vec3 h=vec3(.531,.422,.136)*(.773+shimmer*.516)+vec3(1.,.815,.314)*l*.367;
    h+=vec3(.983,.711,.24)*gauss(p.x/.037)*(.20+.67*shimmer);
    vec3 lit=texture(detail,st).rgb;
    vec3 soup=mix(h,lit,.433);
    c=mix(c,soup,s(.327,.156,r)*s(.030,.015,abs(p.y))*u0);
    float ring=gauss((r-.052-.009*sin(42.*sec))/.022)*(.15+.87*pow(rnd,2.));
    c+=ivory*ring*.67*u0;
 }
 if(abs(x)<.119&&y>.53&&y<.711){
    // wind-raised crown at the point of entry
    vec2 h=vec2(x,y-impact);
    float w=.016+.0115*(.57+.431*sin(33.*sec+sign(x)*1.32));
    float pr=abs(abs(x)-(.037+.0055*sin(27.1*sec)-h.y*.234));
    float line=-w*gauss(pr/.0086)+.006*(rnd-.41);
    float mask=s(.002,-.001,line-h.y)*s(.012,-.004,h.y)*gauss(x/.064);
    vec3 splash=vec3(.691,.47,.161)*(.718+rnd*.653)+ivory*gauss((line-h.y)/.003)*.712;
    splash+=ivory*gauss((pr-.0046)/.002)*gauss(h.y/.016)*(.19+.87*rnd);
    c=mix(c,splash,u0*mask*.843);
 }
 float v0=sqrt(.0215+cent);
 float h0=.0116*(.639+.361*exp(-6.*cent))+.0036*exp(-12.*cent);
 float r1=v0*3.27-speed*3.31;
 float irregular=(noise(vec2(r1*3.6+1.394,0.))-.5)*.114+(noise(vec2(r1*9.17,3.61))-.5)*.052;
 float offset=.00111*sin(4.3*r1)*(.48+.56*y)+.00033*sin(r1*27.);
 float beam=(h0+(y>.61?.0024*gauss((y-.68)/.024):0.))*(1.+irregular)*(.816+.184*u0)*end;
 float sX=(x-offset)/max(.0001,beam);
 if(abs(sX)<1.08&&y<impact+.006){
    // dielectric cylinder. Striated highlights travel with the accelerated liquid.
    float nx=clamp(sX,-1.,1.);
    float bump=noise(vec2(5.*nx+sin(r1*13.),r1*8.))-.5;
    float nz=sqrt(max(.0,1.-nx*nx));
    float a=asin(nx)+irregular+.173*bump;
    float stripes=.527+.591*noise(vec2(a*17.+1.1*bump,r1*4.3));
    vec3 edge=vec3(1.,.765,.414);
    float left=gauss((a+.759)/.158)+.535*gauss((a+.248)/.071);
    float right=.634*gauss((a-.736)/.095)+.838*gauss((a-1.01)/.124);
    vec3 layer=vec3(.332,.186,.061)*stripes+vec3(.721,.457,.132)*pow(1.-nz,1.57);
    layer+=edge*(left+right)*stripes;
    layer+=vec3(.963,.526,.046)*gauss(a/.346)*.138;
    vec3 realLight=texture(detail,vec2(.5+nx*h0,y)).rgb;
    layer=mix(layer,realLight,.457);
    layer+=ivory*(s(.516,.663,y)*.5*gauss(a/.56)+.261*s(.753,.92,stripes)*gauss(a/.47));
    c=mix(c,layer,s(1.036,.92,abs(sX))*s(.687,.674,y));
 }
 if(st.y>.36&&st.y<.708&&abs(x)<.179){
    for(int j=0;j<38;j++){
       float h=float(j);
       vec3 z=hash32(vec2(9.,h));
       float age=fract(sec*(1.994+z.x*1.471)+z.z);
       float vel=(z.y-.5)*.447;
       float rise=.026+.127*pow(z.x,3.);
       vec2 center=vec2(.038*sign(vel)+vel*age,-4.*rise*age*(1.-age)+.006*(z.z-.6));
       vec2 d=p-center;
       d.y-=d.x*vel*.232;
       float size=.00124+.005*pow(z.z,2.);
       c=smallDrop(c,d,size,vec3(1.,.674,.206),vec3(1.,.922,.607));
    }
 }
 c=vapour(c,vec2(x*.965+.062,(impact-y)*1.51),sec+.366,.174,vec3(.954,.793,.608));
 return c;
}
vec3 salt(vec2 q){
 float ix=q.x-.5;
 float t=s(408.,417.,fr);
 float d=textureLod(splitMap,vec2(.5,q.y*crop.z+crop.y-.5*crop.z),0.).r-crop.x;
 vec2 st=vec2(.31+ix*.88,.518+(q.y-.5)*.331);
 vec3 c=textureLod(detail,st,.431).rgb;
 float speck=fbm(st*vec2(871.,452.))-.5;
 float glimmer=gauss((ix-d-.006*sin(q.y*6.-fr*.24))/.015)*gauss((q.y-.72+.214*t)/.283);
 c*=vec3(1.192,.852,.292)*(.489+t*.32+.267*speck);
 c+=vec3(.819,.361,.014)*.363*glimmer*(.86+speck);
 c+=vec3(1.,.816,.263)*glimmer*.736*s(.167,.439,speck);
 c*=.873+.17*cos(q.y*3.-1.);
 return c;
}
vec3 revealBridge(vec3 original,vec2 q){
    // The lake shows through openings in the cut paper, then takes over from the left.
    bool second=scene==CROSS;
    float time=second?fr*(13./47.):fr-864.;
    if(time < -14. || time>5.86)return original;
    float lens=.94+(second?.0088:.004)*time;
    vec2 uv=vec2(.493,.491)+(q-.5)*vec2(.518,.51883)*lens;
    vec2 paperUV=.5+(q-.5)*lens;
    float lod=log2(3840./res.x);
    vec3 page=second?textureLod(detail,paperUV,max(.0,lod)).rgb:original;
    vec3 water=second?original:bridgeLight(textureLod(detail,uv,max(.0,lod-.94)).rgb,q,0.);
    float stock=s(.076,.503,page.g)*s(.138,.34,page.b+.317*page.g);
    float x=q.x-.5;
    float dx=abs(x);
    float center=gauss((q.y-.581)/.091)*s(.071,.039,dx);
    float shine=s(-14.,-5.,time);
    float opening=shine*center*stock;
    float grain=fbm(q*vec2(17.,19.));
    float paperFiber=noise(q*vec2(246.,519.))-.5;
    // Catch the double pulse of 明 月. A first push exposes the central arch.
    // The outside edge of the paper follows the answering note four frames later.
    float sideB=.812*s(-1.674,5.41,time)+.188*s(-1.91,1.18,time);
    float dir=x<0.?s(-10.64,.41,time):sideB;
    float speed=dir-.015-.816*(dx*2.);
    speed+=.071*(grain-.5)+.017*paperFiber+.036*(q.y-.497);
    float ink=s(-.141,.096,speed-.1*(1.-stock));
    float rag=s(.01,.117,dir);
    float m=ink*rag;
    if(x<0.&&time>=-.21)m=1.;
    m=max(m,s(.848,.997,dir));
    if(time>=5.65)m=1.;
    float fade=s(-9.,-1.,time)*s(5.22,2.,time);
    float gold=gauss((speed-.052)/.102)*rag*s(1.,.931,dir);
    vec3 illuminated=page+vec3(.492,.266,.076)*(stock*.858+.142)*shine*gauss(dx/.117);
    illuminated+=vec3(.366,.181,.025)*gold*(.96+paperFiber);
    vec3 z=mix(illuminated,water,max(m,opening));
    z+=vec3(.203,.109,.046)*gold*.738;
    return z;
}
vec3 light(vec3 c,vec2 q){
 vec2 st=textureLod(surfaces,q,0.).rg;
 if(scene==CROSS)c=lake(c,q,st);
 if(scene==PAPER||scene==CROSS)c=revealBridge(c,q);
 if(scene==ORANGE)c=glass(c,q,st);
 if(scene==WEN||scene==NIGHT||scene==AVENUE)c=city(c,st);
 if(scene==SILK&&st.x<-.1){
    float t=s(591.,607.8,fr);
    vec2 loc=.5+(q-.5)*(.936+.064*t);
    float b=3.69*(1.-t);
    vec3 silkshade=textureLod(detail,loc,max(b,log2(float(textureSize(detail,0).x)/res.x))).rgb;
    c=silkshade*mix(.084,1.018,pow(t,1.37));
 }
 if(scene==BAMBOO){
    vec2 fixedPoint=vec2(1233./1672.,542./941.);
    vec2 base=position(fixedPoint)-.5;
    float D=1.-(.746-.5)*rig.w;
    vec2 loc=.5+(base*D+rig.yz*(D-1.)/crop.z)*(1.-rig.x)/(D-rig.x);
    float time=max(.0,fr-54.3)/25.;
    loc+=vec2(.013*time,.014+3.774*time*time);
    vec2 d=(q-loc)*vec2(AR,1.);
    d.y/=1.26-.26*s(.0,.136,time);
    vec3 drop=smallDrop(c,d,.00837+.0026*s(.02,.173,time),vec3(.426,.54,.23),vec3(1.,.978,.69));
    c=mix(c,drop,s(52.,55.22,fr));
 }
 if(scene==TEA)c=infusion(c,st);
 if(scene==SHELL&&st.x<.001)c=salt(q);
 if(scene==STEAM||scene==BAO){
    float tm=(fr-374.)/25.;
    float momentum=s(368.,384.,fr)*s(408.,392.,fr);
    c=vapour(c,vec2((q.x-.494)*.66,(1.-q.y)*.84),tm+.46,.378+.391*momentum,vec3(.947,.845,.739));
    c=vapour(c,vec2((q.x-.197)*.816,(1.-q.y)*.897),tm+1.98,.40*momentum,vec3(.824,.771,.674));
 }
 return c;
}

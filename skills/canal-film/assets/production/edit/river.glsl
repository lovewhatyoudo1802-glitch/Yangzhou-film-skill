// The paper and the water occupy the same focal plane. The point of land is photographed at Guazhou.
vec3 swell(vec2 p,float lod){
 return mix(textureLod(slope0,p/18.,lod).xyz,textureLod(slope1,p/18.,lod).xyz,fract(fr));
}
vec3 deltaPlate(vec3 c,vec2 st){
 // Banks, channel and barges are all part of a single photographic plate.
 float g=luma(c);
 float lum=s(.076,.834,g);
 float chroma=max(max(c.r,c.b),c.g)-min(min(c.r,c.b),c.g);
 float tone=gauss((g-.423)/.153);
 float water=tone*s(.108,.022,chroma)*s(.81,.691,st.x);
 water*=max(s(.556,.608,st.y),max(s(.572,.52,1.-st.x)*s(.733,.651,st.x),s(.34,.188,st.x)));
 // Gentle patina on the river greys. Retain the water's actual diffuse reflection.
 vec3 shade=vec3(.006,.049,.056);
 vec3 gold=vec3(.984,.741,.388);
 vec3 tint=mix(shade,vec3(.298,.47,.344),s(.127,.648,g));
 tint=mix(tint,gold,s(.604,.944,g));
 vec3 dye=leveled((c-.081)*1.37,.913)*vec3(1.04,1.016,.847)+shade*.733;
 dye=mix(dye,tint,.261);
 vec3 current=vec3(.191,.359,.322)+.917*(c-.392);
 float gliss=gauss((st.x-.599-.066*(st.y-.47))/.032);
 current+=vec3(.264,.199,.075)*gliss*(.67+.38*noise(st*vec2(27.,7.)));
 dye=mix(dye,current,.553*water);
 float sun=gauss((st.y+.287*st.x-.251)/.115);
 dye+=vec3(.135,.084,.037)*sun;
 return max(vec3(.001),dye);
}
// Camera over the old ferry at Guazhou. The measure is in projected world coordinates (4000 px across).
// The two secants were surveyed on the published still, with the left jetty excluded.
vec2 shores(float y){
 float l=.510+.085*y+.0032*sin(y*15.);
 l-=.0092*gauss((y-.242)/.041);
 l-=.011*gauss((y-.457)/.024);
 l-=.049*s(.536,.586,y);
 l-=.239*s(.577,.643,y);
 float r=.683+.048*y+.002*sin(y*17.3-.75);
 r-=.0453*s(.476,.489,y)*s(.627,.612,y);
 return vec2(l,r);
}
float marineClock(){
 float j=(fr-144.)*4.2666666667;
 float accent=4.31*s(22.,39.,j)*s(63.,47.,j);
 return scene==WANG?61.+(j-65.)*1.061+accent:61.+(fr-248.)*28./27.;
}
vec4 keel(vec2 p,float level){
 if(any(greaterThan(abs(p-.5),vec2(.4997))))return vec4(.0);
 return textureLod(boat,p,clamp(level,0.,9.));
}
vec3 lightBoat(vec3 water,vec2 st,float span,float z,float scale){
 // The V at the foot of the lower fishtail runs out into a shaded bow wave.
 vec2 xy=vec2(.609+.000084*(z-44.),.422-.00134*(z-44.));
 float beam=.01836;
 vec2 p=rot((st-xy)*vec2(AR,1.),-.065)/vec2(beam*AR);
 vec2 uv=vec2(p.x+.5,p.y/3.+.5);
 float foot=abs(p.x);
 if(p.y< -1.83||p.y>10.1||foot>3.3)return water;
 float lat=st.y;
 float ts=(z-44.)*.04;
 vec2 n=vec2(noise(st*vec2(813.,392.)+vec2(ts*1.82,.0)),noise(st*vec2(1443.,677.)-ts));
 n-=.5;
 float trail=max(0.,p.y-.972);
 float shore=foot+.109*n.x;
 float spread=.365+.282*trail;
 float tail=s(1.13,2.04,p.y)*s(9.71,3.88,p.y);
 float f=gauss((shore-spread)/(.036+.024*trail))*tail;
 float twin=gauss((shore-spread+.107+.09*n.y)/(.024+.017*trail))*tail;
 float braid=gauss(shore/(.25+trail*.104))*s(1.29,1.63,p.y)*s(8.7,1.64,p.y);
 float fresh=noise(st*vec2(1363.,1300.)+vec2(0.,-.727*ts));
 float curl=sin(42.*(shore-.292*trail)+3.38*n.x+ts*3.56)*tail*gauss((shore-spread)/(.269+.056*trail));
 float tip=gauss((p.y+1.37)/(1.62))*gauss((shore-.39-(p.y+1.36)*.087)/.052)*s(-1.591,-1.244,p.y);
 vec3 spray=vec3(.711,.744,.566);
 vec3 col=water*(1.-.085*curl-.168*twin);
 col+=spray*(.472*tip+.354*f+.197*braid)*(.118+fresh*(1.+.65*n.x));
 if(scene==ROOF){
  // Aerated foam rolls outwards in two narrow wakes, then breaks under the wake of the rudder.
  vec2 eddy=vec2(shore*12.3+.36*n.y,p.y*8.6-ts*4.21);
  float salt=fbm(eddy+.87*fbm(eddy*2.37));
  float line=shore-spread+.042*sin(trail*7.66-6.51*ts)+.118*(salt-.5);
  float foam=s(.37,.66,salt+.067*n.x);
  float seam=gauss(line/(.048+.021*trail))*tail;
  float tip2=gauss((p.y+.886)/1.19)*gauss((shore-.408-(p.y+1.19)*.101+.017*n.y)/.081)*s(-1.48,-1.127,p.y);
  float lag=gauss((line+.14-.016*trail)/(.049+.021*trail))*tail;
  float spin=sin(44.*(line+.012*sin(trail*11.-ts*6.))+.667*n.x+3.9*ts);
  float lobe=s(.0,1.,spin)*gauss(line/(.226+.028*trail))*tail;
  col+=vec3(.58,.659,.52)*(seam*.67+.24*lag+.29*lobe+.426*braid+.49*tip2)*(.153+.93*foam);
  col*=1.-.142*gauss((line+.078)/.056)*tail;
 }
 float lod=log2((1728.*span)/(res.x*beam));
 vec2 shade=vec2(.128,.051)+n*.046;
 float occ=keel(uv-shade,lod+1.96).a;
 float ao=keel(uv+vec2(.029,.026),lod+2.19).a;
 col*=1.-.417*occ-.201*ao;
 vec4 boatMat=keel(uv,lod-.052);
 vec3 boatColor=boatMat.rgb;
 float g=luma(boatColor);
 boatColor=mix(boatColor,vec3(g)*vec3(.929,.998,.979),.455)*vec3(.906,.893,.886);
 boatColor+=vec3(.019,.034,.031)+vec3(.08,.064,.037)*s(.52,.872,g);
 if(scene==ROOF){
    // The edges of the silk canopy are under the gunwales. The west faces pick up the sky.
    float lantern=gauss((uv.y-.28-.018*(z-61.))/.321);
    float xh=gauss((uv.x-.377-.17*uv.y)/.143);
    boatColor*=.899+.117*lantern+.09*xh;
    boatColor+=vec3(.16,.097,.02)*lantern*s(.48,.79,g);
    col*=1.-.47*keel(uv+vec2(.014,.01),lod+3.56).a;
 }
 col=mix(col,boatColor,boatMat.a*.988);
 return mix(water,col,scale);
}
vec3 castWater(vec3 c,vec2 q,float t,vec2 loc,float span){
 vec2 side=shores(loc.y);
 float channel=s(side.x+.007,side.x+.025,loc.x)*s(side.y-.006,side.y-.036,loc.x);
 float wind=fbm(loc*vec2(46.,22.)+vec2(.0,t*.017));
 float scale=pow(2.,clamp(log2(res.x/1920.),-1.,.61));
 float current=noise(vec2(loc.x*407.+wind*3.,loc.y*1290.+t*.063));
 float strip=(loc.x-.607)+.007*sin(loc.y*10.+.041*t)+.034*(wind-.5);
 float shine=gauss(strip/.041)*(.48+.67*wind)*gauss((loc.y-.381)/.369);
 float hot=s(.711,.957,current+.16*(wind-.5))*gauss(strip/.021);
 c+=channel*(vec3(.065,.091,.066)*(wind*1.41-.737)+vec3(.931,.712,.31)*(.116*shine+hot*.437)+vec3(.152,.193,.171)*(.642*current-.309));
 if(scene==ROOF){
    vec2 point=vec2((loc.x-.609)*AR,loc.y-.392);
    vec2 p=point*176.;
    float waveLod=max(.0,log2(512.*176.*span/18./res.x));
    vec3 dn=swell(p,waveLod)+.41*swell(rot(p*2.14,.61)+4.3,waveLod+1.18);
    vec2 d=dn.xy;float land=s(side.x-.0067,side.x+.009,loc.x)*s(side.y+.008,side.y-.016,loc.x);
    float mill=fbm(point*vec2(93.,64.)+d*.19-vec2(.03,.061)*t);
    float sunstrip=gauss((point.x+.023-.21*point.y+.018*(mill-.4))/.043);
    float sun=s(.84,2.21,d.y+.324*d.x)*(.106+.994*sunstrip);
    float base=clamp(.237+.121*dn.y+.31*mill+.069*d.x+.135*sunstrip,.0,1.);
    vec3 shade=mix(vec3(.026,.116,.161),vec3(.386,.535,.398),base);
    shade+=vec3(.379,.239,.061)*sunstrip*(.21+.27*base);
    shade+=vec3(1.,.839,.391)*(.786*sun*sun+.033*sun);
    shade+=vec3(.062,.116,.089)*s(.25,.63,base)*.87;
    c=mix(c,shade,land*.822);
 }
 return lightBoat(c,loc,span,t,s(36.4,40.92,t));
}

// The ferry is printed as it goes past. A pair of moving wave fronts runs up
// the vellum and meets the black swallow-tail on the *actual first Cycles exposure*.
// The parallax, projection and grade are shared across the match into the turning leaf.
vec3 depositLeaf(vec3 sea,vec2 q,vec2 st,float h){
 if(h<11.3)return sea;
 h+=3.36*s(12.21,15.49,h)*s(28.,15.49,h);
 float wash=s(11.1,29.25,h);
 float edge=s(12.,22.9,h);
 float root=s(14.6,28.8,h);
 float dx=q.x-.50;
 float dist=abs(dx);
 float flutter=fbm(st*vec2(133.,230.))-.5;
 float pulp=fbm(q*vec2(53.,88.))-.5;
 float drop=fbm(vec2(st.x*27.,st.y*43.1))-.5;
 float shine=noise(st*vec2(398.,748.)+vec2(0.,h*.045));
 // Extrapolate the measured camera homography between negative 0256 and 0257.
 // The leaf keeps sliding up with the wake. Extrapolate only through the blank head margin.
 float early=max(0.,29.-h);
 float approach=mix(early,12.6,s(9.,15.,early));
 vec2 b=q;
 b.x=.5+dx*(1.-approach*(.00255+.00046*q.y));
 b.y-=approach*(.00608+.00295*q.y+.00051*sq(q.y));
 float footprint=max(.0,log2(3840./res.x));
 vec3 fibre=textureLod(detail,b,footprint).rgb;
 vec3 linen=textureLod(detail,b,max(4.,footprint+5.79)).rgb;
 // A woodcut of the harbour appears for a moment, before the strokes take.
 vec3 desk=vec3(.069,.036,.021)*(.804+.274*noise(q*vec2(25.,4.)));
 fibre=mix(desk,fibre,s(-.0047,-.0003,b.y));
 float L=luma(sea);
 float film=s(.097,.631,L);
 vec3 print=vec3(.078,.058,.031)+(.34+.62*film)*linen*vec3(.996,.934,.829);
 float blend=s(-.107,.136,q.y+.416*dist-1.14+1.166*edge+.085*flutter+.148*drop+.064*pulp);
 float border=gauss((q.y+.416*dist-1.14+1.166*edge+.101*drop+.055*flutter)/.097);
 vec3 screenSea=mix(sea,print,blend*.872*s(.04,.18,wash));
 screenSea+=vec3(.294,.186,.062)*border*edge*(shine+.5);
 float y=q.y+1.32*dist+.1*flutter+.194*drop+.037*pulp;
 float angle=y-(1.693-2.072*root);
 float bleed=s(-.201,.212,angle);
 // Letterpress advances from the margins. Leave the skiff moving in a strip of water
 // until its bow arrives at the first fishtail on the gutter.
 float width=.127*(1.-s(14.5,25.4,h))+.0117;
 float low=dist-width+.0092*flutter+.016*drop+.0072*sin(15.*q.y);
 float left=s(-.037,.019,low);
 float fill=max(s(24.11,28.5,h),s(15.5,24.,h)*s(.368,.496,q.y+.45*dist+.19*root+.022*flutter));
 float paint=bleed*max(left,fill);
 float hue=s(-.17,.063,angle)*s(.431,.052,angle);
 vec3 ink=mix(screenSea,fibre,paint);
 ink+=hue*(1.-paint)*.249*linen*(.35+.65*shine);
 float streak=gauss((dist-width+.009*drop)/.006)*s(14.3,19.,h)*s(26.6,21.4,h)*s(.991,.318,q.y)*(.33+.38*shine);
 ink+=vec3(.269,.216,.126)*streak*(.5+shine);
 return mix(ink,fibre,s(24.34,28.7,h));
}

vec3 water(vec3 c,vec2 q){
 float t=marineClock();
 if(scene==ROOF)return depositLeaf(castWater(deltaPlate(c,field(q)),q,t,field(q),crop.z),q,field(q),t-61.);
 if(scene!=WANG || t<23.65)return c;
 // The camera centres over the actual scan. The twin rules move towards the two quays
 // as the paper opens. The slope converges to that of the aerial camera at t=61.
 float span=.710-.00353*(t-45.);
 vec2 cen=vec2(.606+.000202*(t-45.),.371+.00332*(t-45.));
 vec2 st=cen+(q-.5)*span;
 vec2 sh=shores(st.y);
 float aspect=1.-s(37.,54.,t);
 float growth=s(38.55,51.6,t);
 float slide=s(30.,36.,t);
 float ripple=(noise(vec2(st.y*223.,1.))-.5)*.00208+(noise(vec2(st.y*42.,2.))-.5)*.00522;
 float spine=.5-.00431*(q.y-.5)*crop.w;
 float d=q.x-spine;float width=.03872/crop.z;
 float dest=(d<.0?cen.x-sh.x:sh.y-cen.x)/span;
 // The paper always remains developable. First keep two straight rules. At the
 // fork the reeds dissolve into the jetty rather than distorting the other columns.
 float datum=d<.0?.512+.068*st.y:.684+.047*st.y;
 float registration=abs(cen.x-datum)/span;
 float bank=mix(max(width,.106),registration,s(40.,51.,t));
 float edge=mix(width,bank,growth);
 float extra=edge-width;
 float waterline=edge;
 float fromBank=(dest-registration+ripple)*s(44.3,54.75,t);
 waterline+=fromBank;
 float distance=abs(d)-waterline;
 vec2 ref=q;
 ref.x=spine+sign(d)*max(.0,abs(d)-extra);
 ref.y=.5+(q.y-.5)*(1.+.024*gauss((abs(d)-edge)/.134)*growth);
 vec3 sheet=textureLod(rawTex,ref,0.).rgb;
 vec3 book=mix(c,sheet,slide);
 vec3 sea=deltaPlate(textureLod(detail,st,max(.0,log2(4000.*span/res.x))).rgb,st);
 vec3 painted=castWater(sea,q,t,st,span);
 float pulp=fbm(ref*vec2(131.,56.));
 float noise2=fbm(st*vec2(48.,24.));
 float detailInk=s(.19,.028,luma(sea))+.384*s(.65,.859,luma(sea));
 // The same two column rules which enclose 水中可居者曰州 become the embankments.
 // Read down the column first. Let reflected light overtake the ink, starting in the seal.
 vec2 page=crop.xy+(q-.5)*crop.z*vec2(1.,crop.w);
 float height=.276+.74*s(30.6,41.9,t);
 float crawl=s(.075,-.054,page.y-height+.056*(noise2-.5))*s(.04,.195,page.y+s(33.,42.,t));
 float gate=crawl*s(31.,38.53,t);
 float light=s(24.,32.1,t)*s(41.,30.,t)*gauss((page.y-.262)/.095);
 float within=gate*s(.00134,-.00132,distance+.0024*(pulp-.5));
 float stroke=s(.67,.228,luma(c));
 float washInk=s(30.,34.,t)*s(42.7,35.4,t);
 book=mix(book,book*vec3(.758,.942,.957)+painted*.343,.89*light*stroke*s(.04,.032,abs(page.x-.499)));
 vec3 narrow=painted*(.696+.304*gate)*(.81+.19*s(35.,43.,t));
 // A trace of the letter remains below the water for a fraction of a bar.
 narrow*=1.-.689*stroke*washInk;
 narrow+=vec3(.32,.22,.083)*gate*gauss(d/.015)*(1.-s(35.,42.,t))*(.32+.68*pulp);
 float onPaper=s(42.7,64.5,t);
 float dike=distance+(.062*(pulp-.5)+.183*(noise2-.5))*(1.-s(53.,61.,t));
 float wash=s(-.039,.129, .684*pow(onPaper,1.28)-dike-.043+.039*detailInk)*s(43.,49.,t);
 float mark=s(41.2,51.6,t);
 float kindle=s(-.037,.18, .768*pow(s(41.8,61.7,t),1.18)-dike+.032*detailInk);
 vec3 blockInk=vec3(.052,.089,.092)+vec3(.943,.807,.574)*s(.08,.603,luma(sea))+.143*(pulp-.5);
 float graphite=mark*kindle*(1.-wash)*s(.004,.029,distance);
 book=mix(book,blockInk,.842*graphite);
 book*=1.-.224*gate*gauss(distance/.013)*s(51.,41.,t);
 float run=gauss((distance-.00071)*.5/.000749);
 book+=vec3(.81,.521,.181)*run*gate*(.32+.63*pulp)*s(56.,46.,t);
 vec3 result=mix(book,narrow,within);
 result=mix(result,painted,wash);
 return mix(result,painted,s(56.,60.94,t));
}

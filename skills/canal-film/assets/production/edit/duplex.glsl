// One sheet cut from a single continuous view, two impressions. Pigment is anchored to the stock.
uniform float at,printAmount;
vec3 meter(vec2 st,float lod){return textureLod(rawTex,st,clamp(lod,.0,8.)).rgb;}
float charcoal(vec2 p,float k){return pow(max(.00001,luma(meter(p,k))),.45);}
float inkBand(float n,float centre,float radius){
 float aa=.00146*1080./res.y;
 return s(radius+aa*.5,radius-aa*.5,abs(n-centre));
}
vec3 cutblock(vec3 c,vec2 q){
 // Fine pale ridges at the knife's exit, a deposited dark line at the entrance.
 float px=log2(res.x/1700.);
 vec2 pt=vec2(1.,AR)/1773.;
 vec2 st=q*vec2(AR,1.);
 float t=at/25.;
 vec2 pi=floor(st*2137.);
 float tooth=hash12(pi);
 float pulp=fbm(st*vec2(19.,14.));
 float fiber=noise(st*vec2(74.,943.)+vec2(pulp,6.13*pulp));
 float score=noise(st*vec2(279.,154.));
 float itch=score-.5;
 float dx=.697*(fiber-.5)+.609*(pulp-.5);
 vec2 a=q+pt*(vec2(itch,dx)*1.01+.25*(tooth-.5));
 float L=charcoal(a,.63+px);
 float L1=charcoal(a,1.92+px);
 float L2=charcoal(a,3.61+px);
 float avg=charcoal(a,5.17+px);
 float mid=charcoal(a,6.84+px);
 float edge=clamp((L-L1)*1.23+.72*(L1-L2)+.34*(L2-avg),-.28,.27);
 vec2 grad=vec2(charcoal(a+pt*vec2(2.14,0.),1.37+px)-charcoal(a-pt*vec2(2.14,0.),1.37+px),
                charcoal(a+pt*vec2(0.,2.14),1.37+px)-charcoal(a-pt*vec2(0.,2.14),1.37+px));
 float inc=length(grad);
 float value=.416*L+.313*L1+.271*L2+.813*edge+.163*(L2-avg);
 value+=.104*(.448-mid)+.047*(fiber-.5)+.027*(tooth-.5)+.056*(pulp-.5);
 // Unequally spaced, slightly bowed cuts pass through half-tone areas.
 vec2 fibre=vec2(noise(st*3.71),noise(st*6.41+6.3));
 float grain=fbm(st*vec2(14.,31.));
 float y=st.y+.0039*grain+.044*fibre.x+.009*(fibre.y-.5)+.018*st.x;
 float line=sin(TAU*(y*146.+.091*score+.021*tooth));
 float line2=sin(TAU*(st.x*103.+st.y*75.+4.62*fibre.y+grain*.572));
 float screenInk=s(.097,.255,value)*s(.778,.416,value);
 float hatch=s(.328,1.12,line+.43*(grain-.5))*screenInk;
 float crossh=s(.791,1.07,line2)*s(.512,.211,value)*s(.072,.277,value);
 value-=.043*hatch+.024*crossh;
 vec3 ink=vec3(.047,.088,.096);
 vec3 cold=vec3(.133,.253,.239);
 vec3 warm=vec3(.444,.469,.351);
 vec3 yellow=vec3(.786,.682,.487);
 vec3 pith=vec3(.939,.868,.719);
 float r=s(.035,.223,c.r-c.g);
 float red=r*s(.104,.5,L1);
 if(scene==PROLOGUE){
   // the opening glitter is a blind emboss on warm paper
   value=.229+.816*value;
   red*=.35;
 }
 if(scene==DOOR||scene==PRESS||scene==PAPER||scene==TASSEL||scene==CUT){
    cold=mix(cold,vec3(.293,.12,.075),.83);
    warm=vec3(.669,.318,.147);
 }
 if(scene==NIGHT||scene==AVENUE||scene==WEN||scene==DUSK||scene==LACQUER){
    cold=vec3(.076,.163,.181);warm=vec3(.557,.412,.223);
    value+=.04;
 }
 if(scene==WHITE||scene==QILING||scene==SAILS||scene==SUN||scene==CROSS){
    cold=vec3(.181,.279,.272);
    warm=vec3(.374,.463,.392);
    yellow=vec3(.723,.669,.482);
    red*=.23;
    value=mix(value,.153+.769*L1,.177);
 }
 vec3 print=mix(ink,cold,s(.083,.243,value));
 print=mix(print,mix(warm,vec3(.659,.199,.074),red*.876),s(.224,.411,value));
 print=mix(print,mix(yellow,vec3(.886,.394,.141),red*.767),s(.389,.551,value));
 print=mix(print,pith,s(.567,.794,value));
 print=mix(print,print*.678+leveled(c,.659)*.322,.519);
 float relief=s(.048,.201,inc)*s(.024,-.119,edge)+s(.091,.262,-edge);
 print=mix(print,ink*.847,saturate(relief*.843));
 float knife=s(.054,.233,edge)*(.68+.329*tooth);
 print=mix(print,mix(yellow,pith,.656),knife*.83);
 float gold=s(.109,.219,inc+edge*.61)*s(-.043,.143,edge)*s(.563,.837,score);
 print+=gold*vec3(.206,.137,.051);
 print+=vec3(.097,.084,.067)*(tooth-.5)*(.64+.49*L);
 print+=vec3(.053,.052,.047)*dx+.072*(pulp-.5);
 print-=.027*hatch;
 if(scene==PROLOGUE){
     vec3 ivoryP=vec3(.912,.821,.644);
     ivoryP+=vec3(.167,.151,.121)*(pulp-.5)+.038*(fiber-.5)+.062*(tooth-.5);
     ivoryP+=.045*gauss((q.x-.607+.07*q.y-.057*u)/.217);
     vec3 leaf=mix(print*.632,vec3(.607,.477,.284),.314);
     leaf+=vec3(.329,.275,.195)*s(.518,.891,L);
     float tide=s(.88,.515,q.x+.041*pulp+.036*sin(4.71*q.y+5.5*u));
     print=mix(ivoryP,leaf,.653*tide);
     print+=.121*ivory*knife*tide;
 }
 return max(vec3(.0),print);
}
// strength, which leaf carries the print, width of printed half, light from the fold
vec4 form(){
 float g=0.,side=1.,sheet=1.,fold=0.;
 if(scene==PROLOGUE){g=1.;sheet=1.;fold=1.;}
 if(scene==DOOR){g=1.-s(6.,18.,fr);sheet=1.-s(6.3,18.1,fr);fold=1.-s(3.,12.,fr);}
 if(scene==SKY){side=-1.;g=.87;}
 if(scene==BAMBOO){side=-1.;g=.76-.24*u;}
 if(scene==QIN){side=-1.;g=1.-s(.186,.773,u);sheet=1.-s(.217,.721,u);fold=1.-s(.203,.534,u);}
 if(scene==PRESS){g=.346;fold=.0;}
 if(scene==BLOCK){g=.96;fold=.87;}
 if(scene==WANG){g=.682*s(155.52,159.,fr);side=-1.;}
 if(scene==ROOF){side=-1.;g=(.682+.184*s(.13,.53,u))*s(.831,.449,u);}
 if(scene==SAILS){side=-1.;g=1.;}
 if(scene==WAKE){side=-1.;g=1.;sheet=1.-s(.437,1.,u);}
 if(scene==SHELL){side=-1.;g=.0;fold=.0;}
 if(scene==RAIL){g=s(.094,.627,u);fold=.0;}
 if(scene==NEEDLE){g=.91;fold=.0;}
 if(scene==SILK){g=s(.478,.192,u);fold=.0;sheet=1.-s(.163,.528,u);}
 if(scene==TASSEL){side=-1.;g=.61*s(.578,.889,u);}
 if(scene==WHITE||scene==QILING||scene==SUN||scene==WEN||scene==AVENUE||scene==NIGHT){
    side=-1.;g=.84;
 }
 if(scene==CUT){side=-1.;g=s(.694,.273,u);sheet=1.-s(.31,.713,u);}
 if(scene==PAPER){fold=s(854.,862.8,fr);}
 if(scene==CROSS){g=.0;side=1.;fold=s(.102,-.003,u);}
 return vec4(g,side,sheet,fold);
}
vec3 edition(vec3 c,vec2 q){
 if(printAmount<.01)return c;
 vec4 h=form();
 if(h.x+h.w<.0001)return c;
 float x=q.x-.5;
 float n=noise(vec2(q.y*632.,71.));
 float fibre=fbm(q*vec2(77.,25.));
 float sgn=x*h.y;
 float g=(1.-h.z)*(.584+.062*(fibre-.5));
 float F=sgn-g+.000232*(n-.5);
 float deposit=h.x*printAmount*s(-.0007,.0007,F);
 // The margin is carried by the architecture or plant itself. Do not print over a subject.
 if(scene==WANG||scene==ROOF)deposit*=s(.069,.142,.5-q.x+.019*(fibre-.5));
 if(scene==SAILS){
    deposit*=s(.0,.076,.5-q.x);
    if(knobs.z>1.)deposit=.773+.136*s(.41,.217,q.x);
 }
 if(scene==WAKE){
     if(knobs.z>2.5)deposit=.391+.295*s(.55,.268,q.x);
     else deposit*=s(-.081,.069,.5-q.x);
 }
 if(scene==SKY||scene==TASSEL||scene==BAMBOO||scene==CUT){
    float edge=scene==BAMBOO?.044:scene==SKY?.055:scene==CUT?.049:.032;
    float stroke=sgn-edge;
    deposit*=s(-.014,.041,stroke+.011*(fibre-.5));
 }
 if(scene==WHITE||scene==QILING||scene==SUN||scene==WEN||scene==AVENUE||scene==NIGHT){
    float wide=scene==WHITE?.108:scene==WEN?.165:scene==QILING?.108:scene==AVENUE?.031:.083;
    float shore=sgn-wide+.016*(fibre-.5)+.012*(noise(vec2(q.y*16.,4.))-.5);
    deposit*=s(-.046,.096,shore);
 }
 if(deposit>.001)c=mix(c,cutblock(c,q),deposit);
 float d=abs(x);
 float p=h.w;
 bool landmark=scene==QILING||scene==SUN||scene==NIGHT||scene==WEN||scene==WHITE||scene==AVENUE;
 float vent=landmark?s(.409,.349,abs(q.y-.5)):0.;
 if(scene==SAILS)vent=s(.105,.194,q.y)*s(.941,.836,q.y);
 if(p>.001){
    // The fold: two rules on a narrow, unprinted strip, inked with paired fishtails.
    float light=fbm(q*vec2(64.,31.)+vec2(.26,-at*.013));
    float w=(landmark||scene==CUT||scene==TASSEL||scene==SAILS?.00656:.00912)*p;
    p*=(1.-.974*vent)*(landmark?.671:1.);
    float aa=.00059*1920./res.x;
    float slip=d+.00031*(n-.5);
    float m=s(w+aa,w-aa,slip);
    vec3 mulberry=mix(vec3(.664,.475,.262),vec3(1.,.927,.727),.32+.64*fibre);
    mulberry+=.066*(n-.5)+.107*(hash12(floor(q*vec2(3813.,2145.)))-.5);
    float hinge=gauss((x-.00047)/.0021);
    mulberry*=1.-.131*hinge;
    float ka=inkBand(slip*AR,w*AR*.822,.000739)+.751*inkBand(slip*AR,w*AR*.716,.000382);
    float mark=abs(.5-q.y);
    float pos=mark-(landmark?.427:(scene==SAILS?.413:.284));
    float tip=abs(x)*AR;
    float barb=(pos+.0066-tip*.587);
    float dart=s(-aa,aa,barb)*s(.0092+aa,.0092-aa,pos)*s(.0129+aa,.0129-aa,tip);
    float trace=s(.0129+aa,.0129-aa,tip)*inkBand(pos,.0121,.00072);
    float stroke=inkBand(x*AR,.0,.000877)*s(.009,.015,pos);
    vec3 carbon=vec3(.111,.098,.067);
    vec3 rule=mix(mulberry,carbon,.9*saturate(ka+dart+trace+stroke));
    c*=1.-.306*exp(-146.*d)*p;
    c+=vec3(.188,.098,.043)*gauss((x+w+.0011)/.0053)*p;
    c=mix(c,rule,p*m);
    c+=.291*ivory*gauss((slip-w)/.00082)*light*p;
 }
 return c;
}

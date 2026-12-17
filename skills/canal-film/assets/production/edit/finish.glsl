in vec2 uv;
out vec4 color;
uniform vec4 write;
uniform float ev;
uniform float toning;
uniform float titleMode;

vec3 negative(vec2 q){
 vec3 c=pic(q);
 if(toning<.1)return screen(c);
 float k=log2(res.x/2180.);
 vec3 near1=meter(q,1.34+.361*k);
 vec3 near2=meter(q,3.37+.846*k);
 vec3 far1=meter(q,5.21+k);
 vec3 far2=meter(q,6.99+k);
 float L=luma(c);
 // Microcontrast in perceptual space, limited so roof tiles and fine type stay calm.
 vec3 orig=screen(c);
 vec3 p=screen(near1);
 vec3 r=screen(near2);
 float delta=luma(orig)-luma(p);
 float enhance=.199;
 if(scene==WHITE||scene==SUN||scene==QILING)enhance=.143;
 float sharpen=enhance*clamp(delta,-.111,.132)+.053*clamp(luma(p)-luma(r),-.109,.118);
 vec3 image=linearize(orig+sharpen);
 // Soft scatter through two scales of lens diffusion, a slight warm component around highlights.
 vec3 base=.31*near2+.493*far1+.197*far2;
 float veil=s(.002,.386,luma(base));
 float strength=.043;
 if(scene==PAGE||scene==ZHOU||scene==CITRUS||scene==WANG)strength=.017;
 vec3 c2=mix(image,base,strength*.429)+strength*veil*base*vec3(1.076,.734,.533);
 vec3 bloom=vec3(.12,.053,.027)*max(luma(near2)-.39,.0)+vec3(.049,.042,.033)*max(luma(far1)-.21,0.);
 c2+=bloom;
 vec2 w=(q-.5)*vec2(.961,.801);
 float d=dot(w,w);
 c2*=exp2(ev)*exp2(-.697*d-1.39*d*d);
 float tone=luma(c2);
 // A gentle shoulder and an open blue-black toe to bring all lights into one film space.
 c2=screen(c2);
 float lo=s(.0,.36,luma(c2));
 float hi=s(.42,.88,luma(c2));
 float mid=s(.13,.536,luma(c2))*(1.-hi);
 vec3 shade=vec3(.015,.028,.036);
 c2=c2*(1.016+.035*mid-.063*(1.-lo));
 c2=c2*mix(vec3(.928,1.016,1.037),vec3(1.02,1.001,.963),lo);
 c2+=shade*pow(1.-lo,1.751);
 c2+=vec3(.0091,.0049,.0001)*mid;
 c2=leveled(c2,.975+.021*mid);
 vec3 b=max(vec3(0.),c2-.797);
 c2=min(c2,vec3(.797))+b/pow(1.+pow(b/.222,vec3(3.26)),vec3(1./3.26));
 return c2;
}
vec3 verse(vec2 q,vec3 c){
 if(write.w<.01)return c;
 vec2 wordPoint=q;
 if(scene==WANG)wordPoint.x-=.0934;
 vec4 m=texture(letter,wordPoint);
 float b=0.;
 if(scene==EGG||scene==SHELL)b=(.425+.221*(scene==EGG?(1.-s(.13,.68,u)):0.))*gauss((q.x-.927)/.071)*gauss((q.y-.347)/.337);
 if(scene==ORANGE)b=.523*gauss((q.x-.841)/.114)*gauss((q.y-.389)/.414);
 if(scene==QIN)b=.174*gauss((q.x-.883)/.11)*gauss((q.y-.284)/.323);
 if(scene==DUSK){
    b=.153*gauss((abs(q.x-.5)-.31)/.136)*gauss((q.y-.447)/.29);
    if(titleMode==1.)b=.304*gauss((q.x-.189)/.139)*gauss((q.y-.467)/.339);
 }
 c*=1.-b*write.y;
 bool answer=scene==CROSS||scene==ARCH||scene==CANOPY||scene==QILING||scene==SUN||scene==WEN||scene==AVENUE||scene==NIGHT||scene==LEDGE;
 if(answer){
    // A side light instead of a pool of darkness below the writing.
    float margin=(1.-s(.05,.399,q.x))*(.934+.066*fbm(q*vec2(9.,2.)));
    c*=1.-(scene==QILING?.237:scene==SUN?.201:scene==ARCH?.249:.124)*margin*write.y;
 }
 float stroke=m.g/max(.00007,m.r);
 float reach=write.x-stroke;
 if(scene==PROLOGUE||answer){
    // Each character has its own downstroke, measured in 25 fps exposures.
    // The first reading is in three groups. In the answer even the upbeats carry a word.
    bool opening=scene==PROLOGUE;
    int id=int(clamp(floor(.5+(q.y-(opening?.208:.218))*2160./(opening?183.:175.)),0.,6.));
    const float first[7]=float[7](1.98,8.98,22.98,29.98,43.98,50.98,57.98);
    const float last[7]=float[7](.41,16.38,28.38,40.38,50.38,60.38,70.38);
    float wet=opening?first[id]:last[id];
    float bias=(stroke-(opening?.016:.012))/(opening?.872:.871)*7.-float(id);
    if(opening&&id==4)bias=(q.x-.777)/.033;
    float pace=opening?3.73:3.47;
    float ink=(write.x-wet)/pace+(opening?.552:.79);
    reach=(ink-clamp(bias,.0,1.))*.188;
 }
 float h=s(-.027,.021,reach);
 if(answer){
    // Keep the natural skyscape and put a thin contact shadow just below the relief.
    float density=textureLod(letter,wordPoint-vec2(.00026,.00082),2.54).r;
    float edge=textureLod(letter,wordPoint,3.68).r;
    float cut=s(.016,.215,density)*.713+.232*s(.027,.18,edge);
    c=mix(c,vec3(.046,.029,.011),cut*write.y*h);
 }
 float young=gauss((reach-.018)/.086);
 float l=log2(res.x/1728.);
 float shadow=textureLod(letter,wordPoint-vec2(.0007,.002),3.79).r;
 float gild=textureLod(letter,wordPoint,4.55).r;
 float paper=noise(q*vec2(2761.,1553.));
 float gold=fbm(q*vec2(21.,16.));
 vec3 pigment=vec3(.984,.921,.778);
 if(scene==DUSK){
    pigment=mix(vec3(.816,.579,.255),vec3(1.08,1.047,.89),.217+.911*gold);
    pigment+=vec3(.135,.137,.14)*(paper-.5);
    pigment+=ivory*.172*gauss((q.x-write.x-.059+.16*q.y)/.074);
 }else{
    pigment+=vec3(.079,.087,.095)*(paper-.5);
 }
 if(scene==PROLOGUE)pigment=vec3(.121,.112,.08);
 if(answer)pigment=mix(pigment,vec3(1.,.947,.781),.49);
 c=c*(1.-.43*shadow*write.y*h);
 c+=vec3(.161,.092,.016)*gild*write.y*h;
 c=mix(c,pigment+young*vec3(.156,.106,.027),saturate(h*m.r*write.y));
 float opacity=write.y*write.z;
 c=mix(c,vec3(.947,.777,.531),saturate((m.b+m.a)*opacity*.864));
 c=mix(c,vec3(.773,.117,.043)+vec3(.107,.032,.019)*paper,saturate(m.b*opacity));
 return c;
}
void main(){
 vec3 c=negative(uv);c=edition(c,uv);c=verse(uv,c);
 // Subtle photographic silver grain decorrelated over time and a smaller colour grain.
 vec3 noise1=hash32(gl_FragCoord.xy+vec2(mod(fr,277.)*17.031,91.33*mod(fr,43.)));
 vec3 noise2=hash32(gl_FragCoord.yx+vec2(mod(fr,173.)*17.129,91.33*mod(fr,247.)));
 vec3 rnd=noise1+noise2-1.;
 float exposure=pow(saturate(luma(c)),.479);
 float levels=.0047+.0059*exposure;
 c+=(rnd*.241+rnd.y*.874)*levels*clamp(res.x/2930.,.44,1.);
 color=vec4(clamp(c,0.,1.),1.);
}

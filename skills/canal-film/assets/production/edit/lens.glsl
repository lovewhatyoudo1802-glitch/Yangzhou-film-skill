in vec2 tc;
in vec2 mv;
in float lift;
in float turn;
layout(location=0) out vec4 color;
layout(location=1) out vec2 coords;
vec3 bokeh(vec2 st,float amount){
 vec2 dp=amount*vec2(1.,AR/crop.w); // anamorphic radius
 float l=clamp(log2(max(1.,amount*float(textureSize(plate,0).x)*.76)),.0,4.);
 vec3 c=textureLod(plate,st,l).rgb;
 if(amount<.00023)return c;
 vec3 sum=c*c;
 for(int j=0;j<11;j++){
    float a=float(j)*2.3999632;float r=sqrt((float(j)+.5)/11.);
    vec3 b=textureLod(plate,st+r*vec2(cos(a),sin(a))*dp,l).rgb;
    sum+=b*b;
 }
 return sqrt(sum/12.);
}
// Press the two rules and the opposed fishtails into the original blank margin.
// Coordinates stay on the paper during a rack of focus and the lateral move.
vec3 registerInk(vec3 c,vec2 st,float spine,float w,float mid,float halfGap,float blur){
 float gain=1.-s(.0011,.0092,blur);
 float x=abs(st.x-spine)+.000198*(noise(st*vec2(892.,658.))-.5);
 if(x>w*2.6)return c;
 float aa=.000272*(1920./res.x)*crop.z+.43*blur;
 float bar=s(.000573+aa,.000573-aa,abs(x-.83*w));
 bar+=s(.000346+aa,.000346-aa,abs(x-w));
 float y=(abs(st.y-mid)-halfGap)*.721;
 float cut=s(-aa,aa,y+.0038-x*.589)*s(.0053+aa,.0053-aa,y);
 float foot=s(.00057+aa,.00057-aa,abs(y-.00764));
 float nose=s(.00075+aa,.00075-aa,x)*s(.008,.010,y);
 float black=saturate(.934*bar+cut+foot+nose)*(1.-s(.815*w-aa,.815*w+aa,x));
 black=saturate(black+.898*bar);
 float paper=s(w*1.17+aa,w*1.04-aa,x);
 c*=1.+.085*paper-.093*gauss(x/.0036);
 c=mix(c,vec3(.071,.051,.029)+c*.052,black*gain*(.86+.12*noise(st*942.)));
 return c;
}
vec3 page(vec2 q,vec2 st){
 float rightEdge=.849-(1.-s(.071,.145,st.y))*.0045-.0017*s(.685,.927,st.y)+.00046*(noise(vec2(st.y*151.,0.))-.5);
 float d=st.x-.5;
 bool wang=scene==WANG;
 float focus=abs(q.x-.5+(q.y-.5)*knobs.x*.65);
 float coc=.012*pow(s(.045,.601,focus),1.62);
 if(scene==CITRUS){
    float walk=s(468.8,484.5,fr);
    vec2 aim=vec2(.497-.150*walk,.504+.254*walk);
    float departure=s(478.,487.8,fr);
    focus=abs(q.x-aim.x+.010*(q.y-aim.y));
    float plane=length((q-aim)*vec2(1.,.398));
    coc=.012*pow(s(.044,.531,focus),1.36)+.0023*s(.1,.361,plane);
    coc+=departure*departure*(.0069+.0158*s(.035,.19,plane));
 }
 if(wang){
    float v=(fr-144.)*4.26666667;
    coc*=1.34-.73*s(1.,17.,v)+.28*s(33.,55.,v);
 }
 if(scene==PAGE)coc*=.338+.593*s(193.,217.,fr);
 if(scene==ZHOU)coc*=1.2-.7*u;
 vec3 c=bokeh(st,coc);
 if(scene==PAGE){
    // The actual 2880px crop and the 3000px full exposure share a measured affine transform.
    vec2 uv=(st-vec2(.0618077,.1892667))/vec2(.450006,.435756);
    float fits=s(.021,.075,uv.x)*s(.978,.925,uv.x)*s(.018,.061,uv.y)*s(.984,.93,uv.y);
    float mip=log2(max(1.,coc*3993.+.61));
    vec3 fine=textureLod(detail,uv,mip).rgb;
    c=mix(c,fine,fits);
    float axis=.50105-.00241*(st.y-.494);
    c=registerInk(c,st,axis,.00964,.49,.1327,coc);
    c*=.976+.026*sin(st.x*23.2+.81)+.044*gauss((st.x-axis+.032)/.021)-.184*gauss((st.x-axis)/.016);
 }
 if(wang){
    float v=(fr-144.)*4.26666667;
    float band=st.x-(.49942-.00431*(st.y-.363));
    float mid=s(.044,.0352,abs(band));
    float gate=s(3.,18.,v);
    float glow=gauss((st.y-.214-.51*s(4.,32.3,v))/.19);
    float rim=gauss((abs(band)-.0387)/.0015);
    c*=.982-.121*gate*(1.-mid)+mid*(.033+.063*glow)*gate;
    c*=1.-.131*rim*gate;
 }
 // Transmitted sunlight over irregular mulberry fibres. Keep the ink tangible near the plane of focus.
 float axis=exp(-sq(((q.x-.5)*.935+(q.y-.5)*.054)/.304));
 float beam=q.x-.5+.14*(q.y-.5)-.38*(u-.51);
 float lit=.787+.262*axis+.077*gauss(beam/.119);
 float h=fbm(vec2(st.x*42.,st.y*3.));
 float raking=(fbm(vec2(st.x*287.+5.*h,st.y*19.))-.5)*.076;
 float fuzz=noise(st*vec2(1458.,985.))-.5;
 c=vec3(.039,.021,.008)+(c-.039)*vec3(1.024,.978,.92);
 c*=lit*(.983+raking+.048*(h-.5));
 c*=vec3(1.,.994,.985)+(.033*fuzz*(1.-s(.036,.23,focus)));
 c+=ivory*.031*gauss(beam/.093)*luma(c);
 c=vign(q,c,.55);
 if(scene==CITRUS){
    float walk=s(468.8,484.5,fr);
    vec2 aim=vec2(.497-.150*walk,.504+.254*walk);
    vec2 dx=(q-aim)*vec2(AR,1.);
    float tang=gauss(length(dx)/.278);
    float flare=s(473.6,484.6,fr);
    c*=1.+(.083*walk+.088*flare)*tang;
    c*=mix(vec3(1.),vec3(1.09,.834,.669),flare*tang);
    c+=vec3(.126,.058,.021)*flare*tang;
 }
 if(scene==PAGE){
    float light=s(190.,212.,fr);
    c*=.913+.08*light+.074*gauss((q.x-.501)/.084)*s(201.,213.,fr);
 }
 return max(c,vec3(.004));
}
vec3 dressing(vec2 q,vec2 st,vec3 c){
 float x=q.x-.5;
 float y=q.y-.5;
 float L=luma(c);
 float D=lift;
 float bright=s(.19,.89,L);
 float off=dot(q-.5,vec2(1.,.277));
 if(scene==PROLOGUE){
    float l=s(.274,.911,L);
    vec3 sea=vec3(.013,.037,.048)+vec3(.151,.329,.342)*s(.103,.547,L);
    vec3 path=mix(vec3(.209,.201,.147),vec3(.997,.718,.374),s(.47,.943,L));
    path+=vec3(.165,.149,.11)*s(.808,1.,L);
    vec3 h=mix(sea,path,s(.458,.702,L));
    c=mix(c*vec3(1.,.934,.836),h,.813);
    c*=.843+.206*s(.0,.86,u);
 }else if(scene==PRESS){
    c=leveled(c,.621)*vec3(.93,.929,.78);
    c*=.787+.42*gauss((off+.19-u*.335)/.235);
    c+=.112*bright*ivory*gauss((x+.1-u*.21)/.027);
 }else if(scene==SAILS){
    c=leveled(c,.553);
    c=(c-.22)*1.086+.196;
    c*=mix(vec3(.68,.964,.957),vec3(1.186,1.031,.844),s(.273,.843,L));
    c+=vec3(.106,.061,.018)*gauss((x+.433-u*.121)/.369);
    c+=vec3(.02,.05,.054)*(1.-s(.093,.498,L));
    if(knobs.z>1.){
        vec3 air=texture(plate,st).rgb;
        float wing=s(.668,.927,air.b)*s(.49,.872,L);
        vec3 cold=mix(vec3(.006,.065,.076),vec3(.123,.263,.233),s(.049,.466,L));
        vec3 warm=mix(cold,vec3(.789,.56,.219),s(.357,.787,L));
        c=mix(air*vec3(1.,.921,.723),warm,.767);
        c+=vec3(.144,.087,.022)*gauss((q.x+.427*q.y-.28)/.311);
        c=mix(c,air*vec3(1.083,.953,.757),wing*.897);
    }
 }else if(scene==WAKE){
    float k=s(.011,.349,L);
    vec3 forest=mix(vec3(.011,.058,.076),vec3(.124,.306,.181),s(.097,.72,L));
    forest=mix(forest,vec3(.791,.644,.379),s(.532,.893,L));
    float birds=s(.71,.972,c.b);
    vec3 sunbeam=ivory*.047*gauss((off+.177+.215*u)/.119);
    c=mix(c*vec3(.914,.818,.781),forest,.823*(1.-birds))+sunbeam;
    c=mix(c,ivory,birds*.62);
    if(knobs.z>1.){
        vec3 basecol=texture(plate,st).rgb;
        vec3 under=mix(vec3(.011,.064,.084),vec3(.224,.322,.237),s(.114,.659,L));
        vec3 daylight=mix(under,vec3(.917,.71,.469),s(.465,.928,L));
        c=mix(daylight,basecol*vec3(1.06,.842,.708),.224);
        c+=vec3(.226,.158,.086)*s(.74,.973,L);
        if(knobs.z>2.5&&knobs.z<3.5){
          float vermilion=s(.073,.398,basecol.r-.92*basecol.g);
          vec3 pigment=vec3(.07,.025,.018)+vec3(.725,.163,.058)*s(.013,.94,basecol.r);
          vec3 trees=mix(basecol*vec3(.914,.78,.659),forest,.719);
          c=mix(trees,pigment,vermilion);
          c+=vec3(.083,.06,.012)*gauss((q.x+.286*q.y-.506)/.071)*s(.32,.88,L);
        }
        if(knobs.z>=3.5){
          c=mix(leveled(basecol,.673),basecol,.701);
          c*=mix(vec3(.813,.899,.819),vec3(1.036,.942,.826),s(.271,.872,L));
          c+=vec3(.043,.062,.069)*s(.43,.136,L);
        }
    }
 }else if(scene==DOOR){
    float d=abs(st.x-crop.x);
    c*=vec3(.923,.891,.876)*(.762+.335*s(.05,.84,u)+.1*gauss((off-.47*u+.21)/.277));
    c*=1.-turn*.33;
    float l=gauss((d-.002)/.0018);
    float rim=(.952*l+.217*exp(-36.*d))*(.038+s(.18,.71,u));
    c+=vec3(1.,.691,.271)*rim;
    c+=bright*ivory*.114*gauss((off-.54*u+.26)/.048);
    c*=.865+.135*gauss((y+.04)/.473);
 }else if(scene==SKY){
    c=mix(c,vec3(.988,.764,.519),.18*gauss((x+.15)/.19)*gauss((q.y-.15+.157*u)/.51));
    c*=1.055-.19*u;
    if(fr<32.)c+=.105*ivory*(1.-s(24.,32.,fr));
 }else if(scene==BAMBOO){
    float ray=noise(vec2((q.x-q.y*.64+.066*u)*13.,2.1));
    c+=vec3(.756,.826,.47)*.138*gauss((q.y-.5*q.x+.047-.128*u)/.267)*ray;
    c+=ivory*.144*bright*gauss((y+u*.92-.381)/.114);
 }else if(scene==LEAF){
    float spot=gauss((st.x-.506)/.032)*gauss((st.y-.463)/.065);
    c+=bright*ivory*gauss((off+.43-u*.94)/.073)*.257;
    c+=vec3(.629,.355,.012)*.276*spot*gauss((u-.686)/.217);
 }else if(scene==STEAM){
    c*=1.-.21*turn;c+=vec3(.203,.101,.039)*gauss((x+.44-.28*u)/.216);
 }else if(scene==BAO){
    c+=.128*bright*ivory*gauss((off-.531*u+.412)/.147);
 }else if(scene==SHELL){
    float centre=textureLod(splitMap,vec2(.5,st.y),0.).r;
    float e=abs(st.x-centre);
    float cap=s(st.y+.08,st.y-.07,(fr-406.16)*.214);
    if(e<.006&&cap>0.){
       vec3 g=textureLod(plate,st+vec2(-.007,0.),.21).rgb;
       c=mix(c,g,cap*s(.0057,.0017,e));
    }
    c+=vec3(.921,.36,.036)*exp(-e*48.)*(turn*.55);
    c=mix(c,vec3(.968,.774,.519),s(.00193,.00085,e)*s(.005,.33,turn));
    c*=.85+.163*u;
 }else if(scene==EGG||scene==PEEL){
    float g=gauss((off-.89*u+.416)/.094);
    c+=g*ivory*pow(L,4.)*.219;
    c*=vec3(1.,.981,.946)*(.989+.056*s(.1,.8,u));
 }else if(scene==ORANGE){
    c*=vec3(1.035,1.016,.974);
    float flash=gauss((q.x+q.y*.06+.22-u*1.49)/.137);
    c+=ivory*.142*bright*flash;
    float streak=gauss((q.x-.487)/.021)*s(.86,.57,st.y);
    c+=ivory*.11*streak*gauss((u-.53)/.164);
 }else if(scene==RAIL){
    float spot=gauss((st.y-u*.731-.134)/.043);
    c+=ivory*.303*spot*bright;
 }else if(scene==NEEDLE){
    float g=gauss((q.y-.961*u)/.038);
    c+=ivory*.413*g*bright;
 }else if(scene==SILK){
    float wave=gauss((off+.612-1.369*u)/.119);
    c+=wave*ivory*.346*bright;
    c*=1.-.45*turn;
 }else if(scene==LACQUER){
    float spot=gauss((off+.7-u*1.31)/.151);
    vec3 pearl=vec3(.631,.504,.941)+vec3(.31,.472,-.39)*sin(32.*st.x-7.*u+st.y*5.);
    c+=pearl*spot*.557*s(.08,.76,L);
    c*=.936+.139*gauss((off+.339-.714*u)/.196);
 }else if(scene==CHERRY){
    vec3 sunbeam=vec3(1.,.695,.384)*gauss((x+.612-.14*u)/.393)*gauss((y+.324)/.321);
    c=leveled(c,1.036)*(.957+.073*u);
    c+=sunbeam*.146;
    if(knobs.z>.5){c*=mix(vec3(.832,.958,.993),vec3(1.044,.973,.876),s(.27,.86,L));c+=vec3(.009,.034,.045)*s(.452,.079,L);}
 }else if(scene==LAMP){
    float f=.671+.366*s(.1,.61,u)+.029*sin(fr*.92);
    c*=vec3(1.04,.958,.894)*f;
    c+=ivory*.1*gauss((abs(x)-.245)/.23)*gauss((q.y-.63+.234*u)/.33);
 }else if(scene==TASSEL){
    c+=ivory*bright*.34*gauss((y+.354-u*.815)/.07);
 }else if(scene==WHITE||scene==QILING||scene==SUN){
    float haze=fbm(q*vec2(3.7,8.4)+vec2(.077*u,.033*u));
    vec3 warm=vec3(.993,.721,.432);
    vec3 distant=mix(vec3(.016,.057,.069),vec3(.252,.36,.32),s(.055,.573,L));
    distant=mix(distant,warm,s(.478,.877,L));
    if(scene==WHITE){
        c=mix(leveled(c,.71),distant,.389)*vec3(1.05,.996,.915);
        c=(c-.432)*1.215+.363;
        c+=vec3(.079,.066,.041)*s(.175,.814,1.-q.y)*(.28+.63*haze);
    }
    if(scene==QILING){
        c=mix(leveled(c,.827),distant,.193)*vec3(1.051,.928,.787);
        c+=vec3(.051,.031,.012)*gauss((y+.422+.261*x-.047*u)/.29);
    }
    if(scene==SUN){
        c=mix(leveled(c,.85),distant,.166)*vec3(1.093,1.009,.888);
        c+=vec3(.143,.085,.024)*gauss((st.x-.472)/.172)*gauss((st.y-.359)/.094);
    }
    float fog=gauss((q.y-.696+.216*x-.269*haze+.051*u)/.21);
    c=mix(c,vec3(.736,.653,.478),fog*.141*(haze+.38)*s(.013,.29,L));
 }else if(scene==NIGHT){
    c=leveled(c,1.054)*vec3(1.02,.989,.977);
    c+=.14*bright*ivory*gauss((q.y-1.+1.29*u)/.132);
 }else if(scene==AVENUE){
    c+=.191*bright*ivory*gauss((q.y-1.13+1.28*u)/.173);
 }else if(scene==CUT){
    float g=gauss((x+.151-y*.29-.419*u)/.037);
    c+=.265*ivory*g*bright;
 }else if(scene==CROSS){
    c=bridgeLight(c,q,u);
 }else if(scene>=WILLOW&&scene<=PEONY){
    float age=u;
    float l=gauss((off-.098+age*.253)/.317);
    c+=vec3(.069,.044,.019)*l*s(.282,.817,L);
    c=mix(leveled(c,.83),c,.517);
    c*=.832+.175*l;
    c+=vec3(.001,.019,.026)*s(.432,.019,L);
 }else if(scene==ARCH){
    c=bridgeLight(c,q,u);
    c=mix(leveled(c,.811),c,.32)*vec3(1.083,1.056,.912);
    c+=vec3(.167,.096,.035)*gauss((q.x-.515)/.054)*gauss((q.y-.604)/.25)*(.73+.76*u);
    c+=vec3(.412,.243,.067)*gauss(length((st-vec2(.571,.431))*vec2(2.,1.))/.118)*(.96-.53*u);
    c+=vec3(.009,.027,.015)*s(.324,.023,L);
 }else if(scene==CANOPY){
    float tile=s(.026,.217,c.r-c.b)*s(.33,.817,L);
    vec3 shadow=vec3(.011,.043,.049)+leveled(c,.593)*vec3(.684,.797,.661);
    vec3 gilt=leveled(c,.686)*vec3(1.064,.842,.806);
    c=mix(shadow,gilt+vec3(.103,.049,.027),tile);
    float ray=gauss((x+.14-.366*u)/.169);
    c+=vec3(.217,.098,.049)*ray*(.29+tile*.683)*s(.226,.822,L);
    c=mix(c,vec3(.101,.023,.017)+vec3(.936,.574,.421)*s(.17,.848,L),s(.47,1.,u)*.446);
    c*=1.-.322*s(.038,.497,abs(x));
 }else if(scene==SPIRE){
    float light=s(.19,.86,L);
    vec3 red=c;
    c=mix(c,leveled(c,.371),.65);
    c*=mix(vec3(.768,.997,1.029),vec3(1.113,.954,.766),light);
    c+=vec3(.009,.039,.049)*s(.36,.061,L);
    c+=vec3(.221,.134,.068)*light+.076*vec3(1.,.476,.101)*gauss((q.x-.5)/.064)*s(.186,.66,L);
 }else if(scene==LEDGE){
    vec3 basecol=c;
    c=mix(c,leveled(c,.64),.34)*vec3(1.031,1.019,.877);
    c+=vec3(.018,.024,.017)*s(.31,.01,L);
    c+=vec3(.183,.097,.032)*s(.357,.821,L);
    if(knobs.z>.5){
       c+=vec3(.003,.024,.032)*s(.4,.06,L);
       c*=mix(vec3(.771,1.,1.028),vec3(1.067,.959,.812),s(.085,.706,L));
       if(knobs.z<1.5)c+=vec3(.077,.024,.006)*s(.317,.81,L);
       if(knobs.z<1.1){
          // Keep the hour and the deep blue over the museum continuous through both approaches.
          float sky=s(.53,.212,q.y)*s(.034,.168,basecol.b-basecol.r)*s(.146,.282,L);
          vec3 blue=basecol*vec3(.261,.298,.424)+vec3(.025,.012,.019);
          c=mix(c,blue,sky);
          c=mix(c,basecol*vec3(.781,.929,1.089)+vec3(.011,.026,.034),s(.25,.12,L)*.463);
       }
       if(knobs.z>2.5&&knobs.z<3.5)c*=vec3(.964,1.133,1.211);
       if(knobs.z>4.5){
         float red=s(.087,.351,basecol.r-max(basecol.b,basecol.g));
         vec3 shade=vec3(.006,.041,.052);
         vec3 ember=vec3(.791,.190,.087);
         vec3 amber=vec3(1.008,.724,.377);
         float x=st.x,y=st.y;
         if(knobs.z<5.5){
            vec3 bank=shade+mix(vec3(.335,.461,.40),vec3(.722,.471,.222),s(.155,.56,L))*pow(max(0.,L),1.67);
            float warm=s(.531,.952,L);
            bank+=vec3(.328,.161,.136)*warm;
            float sky=s(.615,.912,L)*s(.482,.351,y);
            vec3 haze=mix(vec3(.837,.454,.278),vec3(1.002,.747,.446),s(.011,.416,y));
            haze*=.887+.151*s(.78,.976,L);
            vec3 tone=mix(bank,haze,sky);
            float pool=s(.41,.627,L)*s(.421,.562,y)*s(.073,.009,max(basecol.r,basecol.g)-basecol.b)*s(.114,.006,abs(basecol.r-basecol.g));
            float ribbon=gauss((x-.523-.025*y)/.137);
            float d=noise(st*vec2(491.,1278.)+vec2(0.,4.*u));
            tone+=vec3(.39,.299,.113)*pool*(.254+.75*ribbon)*(.64+.43*d);
            tone+=vec3(.143,.071,.03)*gauss((x-.286)/.208)*gauss((y-.408)/.218);
            vec3 lacquer=shade+vec3(1.106,.183,.064)*pow(basecol.r,1.66)+vec3(.932,.642,.31)*s(.46,.838,L);
            c=mix(tone,lacquer,.921*red);
         }else{
           vec3 tone=mix(leveled(basecol,.806),shade+basecol,.381)*vec3(1.023,.963,.819);
           float sky2=s(.356,.664,L)*s(.38,.204,st.y+.37*(st.x-.546));
           float sunset=s(.014,.41,st.y+.341*(st.x-.546));
           tone=mix(tone,vec3(.872,.57,.34)+vec3(.136,.214,.182)*sunset,sky2*.874);
           tone+=vec3(.0,.018,.023)*s(.348,.03,L)+vec3(.118,.068,.025)*s(.32,.79,L);
           c=mix(tone,shade+vec3(1.233,.221,.098)*pow(basecol.r,1.49),red*.914*s(.641,.256,L)*s(.279,.417,st.y));
           c+=vec3(.056,.05,.019)*gauss((q.y-.21)/.197)*gauss((q.x-.122)/.269);
           c+=vec3(.123,.082,.031)*gauss((st.y-.946+1.01*u-.16*st.x)/.096)*(.17+.88*red);
         }
       }
    }
 }else if(scene==DUSK){
    float edge=s(.914,.503,q.y);
    vec3 a=vec3(.054,.158,.177);
    c=mix(c,leveled(c,.633),.517);
    c+=vec3(.0,.012,.014)*s(.264,.087,L);
    c*=mix(vec3(.721,.854,.88),vec3(1.185,1.013,.81),s(.094,.659,L));
    c+=vec3(.252,.114,.031)*gauss((q.y-.122)/.221)*gauss((q.x-.274)/.342)*s(.124,.592,L);
    c+=vec3(.13,.078,.037)*exp(-4.91*u)*gauss((q.x-.491)/.27);
    c*=1.-.171*s(.0,.361,u)*gauss((q.x-.171)/.148);
    c*=1.-.287*gauss((q.x-.697)/.172)*s(.823,1.,q.y)*s(.791,1.,u);
 }
 return c;
}
void main(){
 vec2 q=gl_FragCoord.xy/res;
 coords=tc;
 if(scene==PAGE||scene==CITRUS||scene==WANG||scene==ZHOU){color=vec4(page(q,tc),1.);return;}
 vec3 c=texture(plate,tc).rgb;
 if(scene==SHELL||scene==SILK||scene==DOOR||scene==STEAM){
    float e=abs(tc.x-crop.x);
    if(scene==DOOR&&e<.00051)discard;
 }
 c=dressing(q,tc,c);
 color=vec4(max(c,vec3(0.)),1.);
}

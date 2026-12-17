// Inverse deposition field, float lacquer. Centripetal vortices and
// circular drops preserve local area until the pigment settles on silk.
layout(location=0) out vec4 shade;
layout(location=1) out vec4 surface;
uniform vec4 colour[18];
uniform vec4 operations[384];
uniform int count;
uniform int pattern;
uniform sampler2D chop;
uniform bool test;
vec2 vortex(vec2 x,vec2 c,float k,float a){
 vec2 v=x-c;
 return c+rot(v,a*exp(-dot(v,v)/(k*k)));
}
float fleck(vec2 p,float seed,float r){
 vec2 cell=floor(p);
 vec3 h=hash32(cell+seed);
 vec2 co=fract(p)-.5+(h.xy-.5)*.512;
 return s(r*h.z,r*h.z-.067,length(co*vec2(.81,1.04))) * s(.637,.902,h.z);
}
vec2 ripple(vec2 co,float t){
 return vec2(fbm(co+vec2(t,3.)),fbm(co+vec2(13.,t)))-.5;
}
vec4 pour(vec2 point){
 vec2 u=point;
 float base=float(pattern)*1.89;
 if(pattern>=31){u.x+=.072*sin(point.y*3.41-.661)-.039*cos(point.y*5.3+1.12);
 u.y+=sin(2.*u.x+3.9)*.143+u.x*.245;}
 u+=.00123*ripple(u*284.,base+32.)+.0041*ripple(u*36.,base+3.);
 u+=.023*ripple(u*10.,base+87.);
 float id=0., edge=.0;
 if(pattern>12){u+=(pattern>=31?.012:.021)*ripple(u*24.,45.13+base)+.006*ripple(u*71.,base);}
 for(int i=0;i<count;i++){
    vec4 a=operations[i];
    if(a.z<0.){
      u=vortex(u,a.xy,-a.z,a.w);
    }else if(a.w<-.1){
      u.y+=a.w/10.*exp(-abs(u.x-a.x)/a.z);
    }else{
      vec2 r=u-a.xy;
      float d=dot(r,r),r2=a.z*a.z;
      if(d<=r2){
        id=a.w;
        edge=s(.854,1.,d/r2);
        break;
      }else u=a.xy+r*sqrt(max(.0,1.-r2/d));
    }
 }
 vec4 value=colour[int(id)];
 float spin=fbm(u*21.-37.);
 value.rgb*=.916+.164*spin;
 if(pattern>12){float bleed=fbm(vec2(36.,8.)*u+point*5.);value.rgb*=.674+.414*bleed+.174*spin;
  value.rgb=mix(value.rgb,vec3(.91,.873,.74),clamp(.53*pow(fbm(vec2(70.,13.)*u),2.73)+.23*edge,0.,.85));}
 value.rgb*=1.-edge*.089;
 float intensity=s(.012,.04,id);
 float liquid=fbm(vec2(u.x+.25*spin,u.y)*17.+point*4.);
 value.rgb=mix(value.rgb,vec3(.91,.887,.746),.128*intensity*s(.53,.79,liquid));
 if(id<.1)value.rgb=mix(vec3(.977,.951,.855),value.rgb,.311);
 if(pattern>=31){
   float cut=fbm(u*41.)*.76+.24*fbm(u*101.);
   float band=sin((u.y*.7+u.x*.48)*5.44+1.76*cut);
   float gold=s(.99,.999,band)*s(.321,.781,cut);
   value=mix(value,vec4(.96,.728,.38,1.),gold*.97);
   if(id>.0){float glaze=fbm(vec2(224.,26.)*u+point*6.);
    value.rgb*=.73+.56*glaze;
    value.rgb+=vec3(.048,.005,.0)*s(.603,.71,glaze);
   }
 }
 return value;
}
void main(){
 vec2 p=gl_FragCoord.xy/res.xy*2.-1.;
 vec4 m=vec4(.0);
 for(int i=0;i<4;i++){
   vec2 offset=(vec2(i%2,i/2)-.5)/res;
   m+=.25*pour(p+offset);
 }
 float fib=fbm(p*266.);
 float trace=fbm(p*vec2(26.,326.));
 float dust=hash12(gl_FragCoord.xy+163.);
 float dry=fbm(p*3.+1.);
 float amount=s(.22,.68,fbm(p*11.11))*s(.09,.66,dry);
 float gilt=0.;
 gilt+=fleck(p*142.,81.,.241);
 gilt+=fleck(p*251.,311.,.317)*.79;
 gilt+=fleck(p*476.,568.,.274)*.74;
 gilt=min(gilt,1.)*s(.157,.771,amount);
 gilt+=s(.9989,.9999,dust)*s(.386,.744,dry)*.37;
 gilt=clamp(gilt*(1.7*(.65+.68*dust)),.0,1.);
 if(pattern>12)gilt*=.68;
 m=mix(m,vec4(.958,.739,.413,.97),gilt);
 // The instant the lower part of the leaf left the bath. Wetting at the
 // edge is irregular. The bamboo grip is mounted in this reserve.
 float bound=.702+.019*p.x+.0051*(trace-.5)+.006*(fbm(p*17.)-.5);
 float ink=1.-s(bound-.0013,bound+.0007,p.y);
 vec3 cream=vec3(.969,.931,.838);
 float pigment=s(.04,.43,length(m.rgb-cream));
 m.rgb=mix(cream,m.rgb,ink);
 m.a*=ink;
 float fibres=.093*(fib-.5)+.068*(trace-.5)+.049*(dust-.5);
 m.rgb*=1.+fibres+.029*(dry-.5);
 vec2 stamp=rot(p-vec2(.358,.788),-.042)/vec2(.181,.091)+.5;
 if(all(greaterThan(stamp,vec2(0.))) && all(lessThan(stamp,vec2(1.)))){
   float red=texture(chop,stamp).r*s(.094,.314,fib*.57+dust*.43);
   m.rgb=mix(m.rgb,vec3(.72,.127,.061)*(.746+.31*fib),red);
 }
 vec2 q=p*vec2(.999,1.);
 if(test&&pow(abs(q.x)*(1.+.045*p.y),2.22)+pow(abs(q.y),2.22)>.995)m=vec4(.05,.11,.116,0.);
 shade=vec4(m.rgb,1.);
 surface=vec4(m.a,pigment*ink,.5+fibres,1.);
}

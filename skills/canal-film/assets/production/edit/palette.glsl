// Y increases downward both on stages and in the negative.
uniform vec2 res;
uniform int scene;
uniform float fr,u;
uniform vec4 hull,rig,knobs;
uniform vec4 crop;
uniform int mode;
uniform sampler2D plate,zmap,detail,boat,rawTex,overTex,shine,letter,slope0,slope1,surfaces,splitMap;
const float TAU=6.283185307179586;
const float AR=16./9.;
const vec3 ivory=vec3(1.,.855,.545);
const vec3 amber=vec3(1.,.574,.195);
const vec3 plum=vec3(.653,.062,.011);
float saturate(float x){return clamp(x,0.,1.);}
vec2 saturate(vec2 x){return clamp(x,vec2(0.),vec2(1.));}
vec3 saturate(vec3 x){return clamp(x,vec3(0.),vec3(1.));}
float sq(float x){return x*x;}
float s(float a,float b,float v){
 float x=saturate((v-a)/(b-a));return x*x*(3.-2.*x);
}
float gauss(float v){return exp(-v*v);}
float luma(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}
float mdis(vec2 p){return length(p*vec2(AR,1));}
float dot2(vec2 t){return dot(t,t);}
float hash12(vec2 p){
 vec3 z=fract(p.xyx*.1031);z+=dot(z,z.yzx+33.33);return fract((z.x+z.y)*z.z);
}
vec3 hash32(vec2 p){
 vec3 z=fract(p.xyx*vec3(.1031,.1030,.0973));z+=dot(z,z.yxz+33.33);return fract((z.xxy+z.yzz)*z.zyx);
}
float random(float k){return fract(sin(k*39.709+21.05)*4373.1585);}
float noise(vec2 p){
 vec2 i=floor(p),a=fract(p);a=a*a*(3.-2.*a);
 return mix(mix(hash12(i),hash12(i+vec2(1,0)),a.x),mix(hash12(i+vec2(0,1)),hash12(i+1.),a.x),a.y);
}
float fbm(vec2 p){
 mat2 r=mat2(1.751,.946,-.946,1.751);
 return .526*noise(p)+.256*noise(r*p)+.126*noise(r*r*p)+.062*noise(r*r*r*p)+.03*noise(r*r*r*r*p);
}
vec2 rot(vec2 v,float a){return mat2(cos(a),sin(a),-sin(a),cos(a))*v;}
vec3 screen(vec3 c){return pow(max(c,vec3(0)),vec3(1./2.22));}
vec3 linearize(vec3 c){return pow(max(c,vec3(0)),vec3(2.22));}
vec2 position(vec2 v){return .5+(v-crop.xy)/vec2(crop.z,crop.z*crop.w);}
vec2 field(vec2 q){return crop.xy+(q-.5)*vec2(crop.z,crop.z*crop.w);}
vec3 pic(vec2 q){return textureLod(rawTex,q,0.).rgb;}
vec3 leveled(vec3 c,float v){return mix(vec3(luma(c)),c,v);}
vec3 vign(vec2 q,vec3 c,float a){return c*(1.-a*dot2((q-.5)*vec2(1.11,1.)));}
vec3 bridgeLight(vec3 c,vec2 q,float p){
    vec3 lower=vec3(.011,.049,.059);
    float off=q.x-.5+.277*(q.y-.5);
    float L=luma(c);
    c=mix(c,leveled(c,.603),.769);
    c=(c-.128)*1.107+.098;
    c+=lower*(1.-s(.10,.452,L));
    c+=vec3(.067,.019,.003)*gauss((off-.18+.13*p)/.286)*s(.19,.89,L);
    return max(c*vec3(1.056,.991,.909),vec3(.0));
}

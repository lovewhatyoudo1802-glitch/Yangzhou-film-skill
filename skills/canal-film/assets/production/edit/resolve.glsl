in vec2 uv;
out vec4 color;
uniform float weight;
uniform float doubleTime,inner;
void main(){
 float w=weight;
 if(doubleTime>-.5){
    // The window comes into focus from the far side of the train, leaving the ink
    // in focal relief for the last two exposures before the peel catches the light.
    float delay=.169*gauss(length((uv-vec2(.349,.765))*vec2(AR,1.))/.471);
    delay+=.127*(1.-uv.x)+.071*uv.y;
    float f=s(.099+delay,.675+delay,doubleTime);
    w*=inner>.5?f:1.-f;
 }
 color=textureLod(rawTex,uv,0.)*w;
}

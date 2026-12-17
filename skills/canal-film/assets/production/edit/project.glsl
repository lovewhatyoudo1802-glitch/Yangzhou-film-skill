in vec2 uv;
out vec4 color;
void main(){
 vec3 c=pic(uv);
 if(scene==WANG||scene==ROOF)c=water(c,uv);
 c=light(c,uv);
 color=vec4(linearize(c),1.);
}

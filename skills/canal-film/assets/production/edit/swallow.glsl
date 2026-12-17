in float depthSky;
out vec4 color;
void main(){
 vec3 c=mix(vec3(.0006,.0017,.0029),vec3(.071,.058,.047),depthSky*.71);
 color=vec4(c,.976);
}

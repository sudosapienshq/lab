#version 330
uniform vec2 anchor;
uniform float scale, turn, gap;
out vec4 color;
float sm(float a,float b,float k){float h=max(k-abs(a-b),0.)/k;return min(a,b)-h*h*k*.25;}
float bone(vec3 p,vec3 a,vec3 b,float r,float s){
 vec3 d=b-a;float t=clamp(dot(p-a,d)/dot(d,d),0.,1.);
 return length(p-a-t*d)-mix(r,s,t);
}
float oval(vec3 p,vec3 r){return (length(p/r)-1.)*min(r.x,min(r.y,r.z));}
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
vec3 indexP(vec3 p){p.xy=rot(gap*.19)*(p.xy-vec2(93,64))+vec2(93,64);return p;}
vec3 thumbP(vec3 p){p.xy=rot(-gap*.14)*(p.xy-vec2(106,2))+vec2(106,2);return p;}
float skin(vec3 p){
 vec3 v=p-vec3(144,48,3);v.xy=rot(.15)*v.xy;
 float d=oval(v,vec3(74,57,36));
 d=sm(d,bone(p*vec3(1,1,1.26),vec3(163,42,2),vec3(360,12,-4),40.,61.)*.79,20.);
 vec3 q=indexP(p);
 float a=bone(q,vec3(-2,16,4),vec3(12,39,8),11.5,12.1);
 a=sm(a,bone(q,vec3(12,39,8),vec3(42,64,16),12.,13.),5.);
 a=sm(a,bone(q,vec3(42,64,16),vec3(97,58,24),13.,15.),6.);
 a=sm(a,bone(p,vec3(97,58,24),vec3(185,36,25),15.,8.),10.);
 d=sm(d,a,12.);
 for(int j=0;j<3;j++){
  float f=float(j);float r=12.1-1.3*f;
  vec3 root=vec3(99.+12.*f,81.+13.*f,6.-18.*f);
  vec3 pip=vec3(45.+18.*f+7.*gap,89.+13.*f+4.*gap,-3.-17.*f);
  vec3 dip=vec3(29.+16.*f,61.+11.*f,-25.-14.*f);
  vec3 tip=vec3(48.+17.*f,44.+10.*f,-43.-12.*f);
  float b=bone(p,root,pip,r+2.,r);
  b=sm(b,bone(p,pip,dip,r,r-1.3),5.);
  b=sm(b,bone(p,dip,tip,r-1.3,r-2.1),5.);
  b=sm(b,bone(p,root,vec3(182.,57.+6.*f,-8.-9.*f),r+2.,10.),10.);
  d=sm(d,b,7.);
 }
 q=thumbP(p);
 float b=bone(q,vec3(-1,-19,7),vec3(33,-22,16),14.4,14.9);
 b=sm(b,bone(q,vec3(33,-22,16),vec3(78,-10,26),14.9,19.),6.);
 b=sm(b,bone(q,vec3(78,-10,26),vec3(133,22,22),19.,24.),15.);
 d=sm(d,b,21.);
 d=sm(d,oval(p-vec3(112,28,20),vec3(43,33,18)),12.);
 return d;
}
vec3 nail(vec3 p,bool top){
 vec3 q=top?indexP(p)-vec3(-5.2,25.2,15.2):thumbP(p)-vec3(9,-22.2,25.1);
 if(top){q.xy=rot(-1.18)*q.xy;q.xz=rot(-.14)*q.xz;q.yz=rot(.65)*q.yz;}
 else{q.xy=rot(.15)*q.xy;q.xz=rot(-.24)*q.xz;q.yz=rot(-.26)*q.yz;}
 return q;
}
float plate(vec3 q,vec2 r){
 vec2 a=abs(q.xy)-r+4.;
 return max(length(max(a,0.))+min(max(a.x,a.y),0.)-4.,abs(q.z+.039*q.y*q.y+.007*q.x*q.x)-1.3);
}
float nails(vec3 p){return min(plate(nail(p,true),vec2(9,6.5)),plate(nail(p,false),vec2(10.3,7.6)));}
float cloth(vec3 p){
 vec3 v=p-vec3(231,31,0);
 v.xy=rot(.157)*v.xy;
 float r=length(v.yz);
 float knit=cos(atan(v.y,v.z)*65.)*.75;
 return min(-sm(54.-r+knit,27.-abs(v.x),7.),-sm(66.-r+4.*cos(v.x*.083+v.y*.021)+.04*v.x,v.x-17.,16.));
}
float dist(vec3 p){return min(sm(skin(p),nails(p),.52),cloth(p));}
void main(){
 vec2 xy=rot(-turn)*((gl_FragCoord.xy-anchor)/scale);
 if(xy.x< -32.||xy.y>170.||xy.y< -132.)discard;
 vec3 p=vec3(xy,110);
 bool hit=false;
 for(int j=0;j<100;j++){float d=dist(p);if(d<.09){hit=true;break;}p.z-=max(.075,d*.82);if(p.z< -90.)break;}
 if(!hit)discard;
 vec2 h=vec2(.53,0);
 vec3 n=normalize(vec3(dist(p+h.xyy)-dist(p-h.xyy),dist(p+h.yxy)-dist(p-h.yxy),dist(p+h.yyx)-dist(p-h.yyx)));
 vec3 l=normalize(vec3(-.47,.76,.56));
 float ao=.37+.36*clamp(dist(p+n*12.)/12.,0.,1.)+.27*clamp(dist(p+n*32.)/32.,0.,1.);
 float k=max(0.,dot(n,l));
 float spec=pow(max(dot(n,normalize(l+vec3(0,0,1))),0.),28.);
 float edge=pow(1.-max(0.,n.z),3.);
 vec3 a=vec3(.246,.119,.092)+vec3(.46,.323,.246)*k+vec3(.09,.07,.05)*spec;
 a+=vec3(.08,.042,.011)*max(-n.y,0.);
 a*=smoothstep(-57.,37.,p.z)*.47+.53;
 vec3 t=thumbP(p),i=indexP(p);
 float fold=0.;
 for(int j=-1;j<=1;j++){
 float f=float(j)*2.6;
 fold+=exp(-abs(t.x-34.-.19*(t.y+21.)+f))*smoothstep(22.,31.,t.z)*(1.-smoothstep(-22.,-8.,t.y));
 fold+=exp(-abs(i.x-42.+.25*(i.y-61.)+f))*smoothstep(20.,27.,i.z)*smoothstep(50.,62.,i.y);
 }
 a*=1.-.21*fold;
 for(int j=0;j<3;j++){
   float f=float(j);
   vec2 v=p.xy-vec2(43.+16.*f+7.*gap,87.+11.*f+4.*gap);
   a*=1.-.11*exp(-abs(v.x+.25*v.y))*exp(-abs(v.y)*.075);
 }
 a+=vec3(.014,.01,.009)*sin(.31*p.y+.045*p.x)*smoothstep(96.,128.,p.x)*(1.-smoothstep(125.,189.,p.x));
 a+=.035*(fract(sin(dot(floor(p.xy*1.6),vec2(57.7,67.1)))*1397.2)-.5);
 if(nails(p)<.25)a=mix(a,vec3(.715,.447,.365)*(.74+.37*k),.78)+.21*spec;
 if(cloth(p)<.23)a=vec3(.017,.056,.063)+vec3(.048,.19,.162)*k;
 a+=edge*mix(vec3(.14,.056,.036),vec3(.37,.235,.1),k);
 color=vec4(a*ao,118./255.);
}

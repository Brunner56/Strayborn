#version 300 es
precision highp float;precision highp int;
uniform vec2 res,off;out vec4 O;
const float PI=3.14159265;
float h1(vec2 p){p=50.*fract(p*.3183099+vec2(.71,.113));return fract(p.x*p.y*(p.x+p.y));}
vec2 h2(vec2 p){return vec2(h1(p),h1(p+31.7));}
float h31(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
vec3 nd(vec2 x){vec2 i=floor(x),f=fract(x),u=f*f*f*(f*(f*6.-15.)+10.),du=30.*f*f*(f*(f-2.)+1.);float a=h1(i),b=h1(i+vec2(1,0)),c=h1(i+vec2(0,1)),d=h1(i+vec2(1,1));return vec3(a+(b-a)*u.x+(c-a)*u.y+(a-b-c+d)*u.x*u.y,du*(vec2(b-a,c-a)+(a-b-c+d)*u.yx));}
float n2(vec2 x){return nd(x).x;}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z);}
const mat2 m2=mat2(.8,-.6,.6,.8);
float fb(vec2 p,int n){float a=0.,b=.5;for(int i=0;i<n;i++){a+=b*n2(p);p=m2*p*2.03;b*=.5;}return a;}
float fb3(vec3 p,int n){float a=0.,b=.5;for(int i=0;i<n;i++){a+=b*n3(p);p=p*2.02+7.;b*=.5;}return a;}
// eroded mountains: octaves are damped where the slope is already steep, which carves ridges and gullies
float ero(vec2 p,int n){float a=0.,b=1.;vec2 d=vec2(0.);for(int i=0;i<n;i++){vec3 q=nd(p);d+=q.yz;a+=b*q.x/(1.+dot(d,d));b*=.5;p=m2*p*2.;}return a;}
float sst(float a,float b,float x){return smoothstep(a,b,x);}
#if SCENE==1
// canyon at dusk: stepped sandstone mesas around a wide valley
const vec3 SUN=normalize(vec3(-.42,.115,-.86)),SC=vec3(1.,.44,.17)*4.6;
float ground(vec2 p,int n){float r=length(p*vec2(1.,1.)),e=fb(p*.0011+vec2(3.1,1.7),n>5?7:4);
 float a=atan(p.x,-p.y),w=r+520.*sst(.15,.75,abs(a+.12));float v=sst(900.,2300.,w);float m=sst(.40,.52,e*.75+.24*v-.09)*sst(420.,1000.,w);
 float bx=fb(p*.0042+9.,n>5?6:3);float h=m*(230.+190.*sst(1500.,4200.,r))+m*(bx-.5)*150.;
 // terraces: hard ledges with sloping talus between them
 float st=34.,k=h/st+.35*(fb(p*.012,3)-.5),f=fract(k);float t=(floor(k)+sst(.0,.42,f)*.72+f*.28)*st;h=mix(h,t,.86*sst(8.,40.,h));
 h+=(fb(p*.03,n>5?6:3)-.5)*9.*sst(200.,700.,r)+(1.-m)*(e-.4)*26.;return h-16.;}
float trees(vec2 p){return sst(.44,.62,fb(p*.006+2.,3))*sst(2200.,700.,length(p))*.55*sst(170.,330.,length(p));}
const float TS=8.,TH=6.;
#endif
#if SCENE==2
// mountain lake at blue hour: conifer slopes falling into still water
const vec3 SUN=normalize(vec3(.38,.30,-.80)),SC=vec3(.62,.78,1.15)*1.7;
float ground(vec2 p,int n){float r=length(p),a=atan(p.x,-p.y);float v=sst(520.,3600.,r+420.*sin(a*mix(2.3,2.,sst(1.2,2.4,abs(a)))+1.)*sst(200.,800.,r));
 float e=ero(p*.00062+vec2(1.3,4.6),n>5?10:6);float h=v*e*860.*(1.+.35*sst(.1,.9,abs(a+.12)))-34.+34.*sst(.0,.12,v);
 h+=sst(1.2,1.8,abs(a))*sst(900.,240.,r)*(46.+30.*fb(p*.008,3))*sst(70.,170.,r);
 h+=(fb(p*.02,n>5?6:3)-.5)*14.*v;return h;}
float trees(vec2 p){return sst(.22,.42,fb(p*.004,3)+.12)*sst(330.,200.,ground(p,4))*step(-23.,ground(p,4));}
const float TS=9.5,TH=21.;
#endif
#if SCENE==3
// a hillside above the city at night
const vec3 SUN=normalize(vec3(-.3,.42,-.7)),SC=vec3(.40,.50,.85)*.55;
float ground(vec2 p,int n){float r=length(p),a=atan(p.x,-p.y);float h=-46.*sst(120.,620.,r);h+=sst(1.15,1.65,abs(a+.05))*sst(120.,480.,r)*(74.+64.*fb(p*.0031+2.,4))*sst(3600.,1500.,r);
 h+=sst(5200.,7600.,r)*(ero(p*.00033+5.,n>5?9:5)*760.);h+=(fb(p*.016,n>5?5:3)-.5)*9.;return h;}
float trees(vec2 p){float r=length(p),a=atan(p.x,-p.y);return sst(.38,.55,fb(p*.0075+4.,3)+.28*sst(1.1,1.5,abs(a+.05))-.05)*sst(2600.,1500.,r)*sst(75.,120.,r)*max(sst(1.05,1.3,abs(a+.05)),sst(230.,330.,r)*sst(700.,480.,r));}
const float TS=9.,TH=15.;
#endif
// one conifer per grid cell: a stack of drooping skirts, roughened so no two read alike. Returns distance and a shade id
vec2 tree(vec3 p,float gy){
vec2 c=floor(p.xz/TS);float d=1e5,id=0.;for(int j=0;j<2;j++)for(int i=0;i<2;i++){vec2 g=c+vec2(i,j)-step(fract(p.xz/TS),vec2(.5)),r=h2(g);vec2 q=(g+.5+(r-.5)*.72)*TS;float k=trees(q);if(k<.02||k*1.02<h1(g+7.3))continue;
  float H=TH*(.55+.75*h1(g+3.))*(.6+.4*k),y=(p.y-gy)/H;if(y>1.12||y<-.25)continue;float R=H*(.17+.07*r.x),u=clamp(y,0.,1.),tier=fract(u*(6.+4.*r.y)),w=R*(1.-u)*(.62+.38*(1.-tier)*1.15);vec2 o=p.xz-q;float an=atan(o.y,o.x),l=length(o);
  w*=.80+.26*sin(an*(5.+floor(r.x*5.))+u*21.+r.y*6.)*.5+.34*(n3(p*vec3(1.6,2.6,1.6))-.35);float t=max((l-w)*.62,(y-1.)*H);if(t<d){d=t;id=r.x+.001;}}return vec2(d,id);}
float hit(vec3 ro,vec3 rd,float mx,out float id,out float gh){float t=2.;id=0.;for(int i=0;i<620;i++){vec3 p=ro+rd*t;float g=ground(p.xz,5),d=p.y-g;gh=g;if(p.y>2600.&&rd.y>0.)break;
  float s=d*.42;if(d<TH*1.4&&t<2600.){vec2 q=tree(p,g);if(q.x<d){s=min(s,max(q.x*.7,.0));if(q.x<.0011*t){id=q.y;return t;}}}
  if(d<.0009*t)return t;t+=max(s,.00055*t+.02);if(t>mx)break;}return-1.;}
vec3 nrmG(vec2 p,float e){return normalize(vec3(ground(p-vec2(e,0),9)-ground(p+vec2(e,0),9),2.*e,ground(p-vec2(0,e),9)-ground(p+vec2(0,e),9)));}
float shade(vec3 p){float s=1.,t=6.;for(int i=0;i<46;i++){vec3 q=p+SUN*t;float d=q.y-ground(q.xz,4);s=min(s,.5+14.*d/t);if(s<0.)break;t+=clamp(d*.6,5.,90.);if(t>3200.)break;}return sst(0.,1.,s);}
float stars(vec3 d){vec2 g=vec2(atan(d.x,-d.z),asin(d.y))*vec2(cos(asin(d.y)),1.)*210.,c=floor(g);float b=h1(c+5.);if(b<.93)return 0.;vec2 o=fract(g)-.5-(h2(c)-.5)*.7;float m=pow((b-.93)/.07,5.);return(m*2.6+.18)*exp(-dot(o,o)*(m>.5?70.:190.));}
vec3 sky(vec3 d){float y=max(d.y,0.),s=max(dot(d,SUN),0.);vec3 c;
#if SCENE==1
 c=mix(vec3(1.05,.42,.16),vec3(.52,.19,.24),sst(0.,.13,y));c=mix(c,vec3(.15,.10,.27),sst(.08,.33,y));c=mix(c,vec3(.035,.045,.15),sst(.28,.75,y));c*=mix(vec3(.30,.30,.50),vec3(.95),pow(s,2.2));c+=vec3(1.,.42,.14)*(pow(s,9.)*.34+pow(s,60.)*.7);
 vec2 q=d.xz/(d.y+.09);float w=fb3(vec3(q*vec2(.55,1.5),1.),6),cl=sst(.47,.78,w+.06*sst(.05,.25,y))*sst(.015,.09,y);float lit=fb3(vec3(q*vec2(.55,1.5)+SUN.xz*.35,1.),4);c=mix(c,mix(vec3(.16,.10,.20),vec3(1.25,.36,.20)*(.22+pow(s,2.)*1.2),sst(.62,.36,lit)),cl*.82);c+=stars(d)*sst(.2,.5,y)*(1.-cl)*.55;
#elif SCENE==2
 c=mix(vec3(.26,.40,.56),vec3(.07,.14,.30),sst(0.,.24,y));c=mix(c,vec3(.018,.035,.10),sst(.18,.65,y));c+=vec3(.42,.34,.38)*exp(-y*15.)*.42*(.4+.6*pow(max(dot(normalize(vec3(d.x,0,d.z)),normalize(vec3(-.5,0,-.8))),0.),3.));
 float md=length(d-SUN);vec3 mn=vec3(0.);if(md<.0215){vec2 m=(d.xy-SUN.xy)/.0215;mn=vec3(1.25,1.2,1.05)*(.72+.36*fb(m*2.3+4.,5))*sst(.0215,.0205,md);}
 vec2 q=d.xz/(d.y+.12);float w=fb3(vec3(q*vec2(.5,1.7)+3.,4.),6),cl=sst(.5,.8,w)*sst(.03,.12,y);c+=stars(d)*sst(.08,.3,y)*(1.-cl);c+=vec3(.45,.55,.75)*(pow(s,220.)*.55+pow(s,26.)*.22);c=mix(c+mn*1.7,vec3(.13,.18,.30)+vec3(.65,.75,.95)*pow(s,24.)*.8,cl*.72);
#else
 c=mix(vec3(.20,.12,.16),vec3(.05,.055,.12),sst(0.,.2,y));c=mix(c,vec3(.012,.016,.048),sst(.15,.6,y));float ct=pow(max(dot(normalize(vec3(d.x,0,d.z)),normalize(vec3(-.05,0,-1.))),0.),5.);c+=vec3(.95,.46,.20)*exp(-y*11.)*.42*ct;
 vec2 q=d.xz/(d.y+.1);float w=fb3(vec3(q*vec2(.6,1.3)+7.,2.),6),cl=sst(.46,.8,w)*sst(.02,.1,y);c+=stars(d)*sst(.1,.35,y)*(1.-cl)*.8;c=mix(c,vec3(.10,.075,.11)+vec3(.5,.24,.12)*ct*exp(-y*5.),cl*.75);
#endif
 return c;}
vec3 fogC(vec3 d){vec3 e=normalize(vec3(d.x,.03,d.z));return sky(e)*
#if SCENE==1
 .62;
#elif SCENE==2
 .60;
#else
 .55;
#endif
}
#if SCENE==3
float sdB(vec3 p,vec3 b){vec3 q=abs(p)-b;return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.);}
// the city: a few thousand towers on a street grid, tallest downtown, each with its own window pattern
vec3 city(vec3 ro,vec3 rd,float mx,out float T){T=-1.;const float C=62.;float t=max(1500.,(-46.-ro.y+190.)/min(rd.y,-1e-4)*0.);t=1050.;if(rd.z>-.2)return vec3(0.);for(int i=0;i<230;i++){vec3 p=ro+rd*t;vec2 g=floor(p.xz/C),f=(fract(p.xz/C)-.5)*C;float r=h1(g+1.),dn=exp(-pow(length((g*C-vec2(-150.,-2350.))/vec2(760.,520.)),2.)),lo=exp(-pow(length((g*C-vec2(-150.,-2700.))/vec2(2500.,1350.)),4.));float H=lo*(9.+26.*r*r)+dn*(56.+270.*pow(r,2.2));vec2 b=vec2(.27+.15*h1(g+5.),.27+.15*h1(g+9.))*C;float d=sdB(vec3(f.x,p.y+46.-H*.5,f.y),vec3(b.x,H*.5,b.y));vec2 e=(.5*C-abs(f))/max(abs(rd.xz),1e-3);
   if(lo>.03&&d<.0009*t){T=t;vec3 q=vec3(f.x,p.y+46.,f.y);bool top=q.y>H-.6;float side=abs(q.x)-b.x>abs(q.z)-b.y?q.z:q.x;float px=t*.0006;vec2 w=vec2(side/3.6,q.y/3.7),wi=floor(w),wf=fract(w);float on=step(mix(.42,.80,h1(g+13.)),h1(wi+g*3.7)),fl=step(.86,h1(vec2(wi.y,g.x+g.y*7.)));float win=sst(.10,.10+.25*px+.05,wf.x)*sst(.92,.86,wf.x)*sst(.22,.3,wf.y)*sst(.86,.8,wf.y);vec3 wc=mix(vec3(1.,.66,.32),mix(vec3(.72,.86,1.),vec3(1.,.82,.58),h1(wi+g)),step(.72,h1(g+21.)));vec3 c=vec3(.010,.011,.024)+vec3(.09,.045,.03)*exp(-q.y/26.);if(!top)c+=wc*win*max(on,fl*.8)*(.35+1.3*h1(wi+2.7+g))*1.5;if(top&&H>150.&&length(q.xz)<3.)c+=vec3(3.,.12,.1);return c;}
   t+=max(min(d*.8,min(e.x,e.y)+.4),.6);if(t>5200.||t>mx)break;}return vec3(0.);}
#endif
#if SCENE==1
// desert floor: cracked, gravelly earth with sagebrush in loose drifts, each bush with its own shaded side
vec3 flats(vec2 p,float t){float g=fb(p*.9,5),w=fb(p*.013+7.,5);vec3 c=mix(vec3(.17,.085,.055),vec3(.30,.165,.10),sst(.3,.7,w*.6+g*.4))*(.72+.56*g);c*=.86+.28*sst(.35,.65,fb(p*vec2(.10,.24),4));
 float dn=sst(.40,.62,fb(p*.021+3.,4)),far=sst(260.,900.,t);
 for(int k=0;k<2;k++){float z=k<1?3.4:1.5;vec2 q=p/z+float(k)*9.3,i=floor(q);for(int b=-1;b<2;b++)for(int a=-1;a<2;a++){vec2 g2=i+vec2(a,b),r=h2(g2+4.);if(h1(g2+11.)>dn*(k<1?.62:.5)+.05)continue;vec2 o=q-g2-.25-.5*r;float R=.20+.22*r.y,l=length(o)+.10*(n2(o*11.+g2*3.)-.5),m=sst(R,R*.72,l);c=mix(c,c*.45,sst(R*1.7,R*.6,length(o-normalize(SUN.xz)*-R*.55))*.75*(1.-far));c=mix(c,mix(vec3(.055,.060,.034),vec3(.17,.15,.085),clamp(.5+dot(o,normalize(SUN.xz))/R*.6+.5*(n2(o*17.)-.5),0.,1.)),m*(1.-far));}}
 return mix(c,mix(vec3(.21,.115,.072),vec3(.115,.095,.055),dn*.7),far*.85);}
#endif
#if SCENE==3
float tent(vec3 p,vec3 b,out float y){y=p.y/b.y;vec2 a=abs(p.xz);float w=mix(b.x,b.x*.86,clamp(p.y/(b.y*.42),0.,1.));float k=clamp((p.y-b.y*.42)/(b.y*.58),0.,1.);w=mix(w,.0,1.-pow(1.-k,1.55));w*=1.-.10*sin(k*PI);return max((max(a.x,a.y*b.x/b.z)-w)*.6,max(p.y-b.y,-p.y-3.));}
vec4 field(vec3 ro,vec3 rd,float mx){vec4 o=vec4(0.,0.,0.,-1.);float bt=1e5;for(int i=0;i<30;i++){float f=float(i);vec2 r=h2(vec2(f,4.7));float a=-1.12+2.2*(f+.5*r.x)/30.,d=190.+150.*r.y;vec2 c=vec2(sin(a),-cos(a))*d;float g=ground(c,9);vec3 b=vec3(7.+6.*h1(vec2(f,9.)),8.+6.*h1(vec2(f,2.)),7.+4.*r.x);float t=d-24.;for(int j=0;j<70;j++){vec3 p=ro+rd*t-vec3(c.x,g,c.y);float an=r.x*1.2;p.xz=mat2(cos(an),-sin(an),sin(an),cos(an))*p.xz;float y,q=tent(p,b,y);if(q<.03){if(t<bt&&t<mx+4.){bt=t;float st=step(.5,fract(atan(p.x,p.z)*2.55));vec3 cl=mix(vec3(1.,.93,.80),h1(vec2(f,6.))<.4?vec3(.95,.22,.12):h1(vec2(f,6.))<.7?vec3(1.,.62,.18):vec3(.25,.45,.85),st*.85);float gl=exp(-y*1.5)*(.8+.4*n3(p*.5));float door=sst(1.9,1.5,abs(p.x+(r.y-.5)*6.))*sst(3.6,3.2,p.y);o=vec4(cl*vec3(1.,.60,.30)*(.10+.85*gl)*.95+vec3(1.,.66,.32)*door*1.1,t);}break;}t+=max(q*.8,.02);if(t>d+30.)break;}}
 // wheel, standing among the tents
 vec3 wc=vec3(-150.,ground(vec2(-150.,-330.),9)+38.,-330.);vec3 fn=normalize(vec3(.35,0,1.));float tw=dot(wc-ro,fn)/dot(rd,fn);if(tw>0.&&tw<bt&&tw<mx+4.){vec3 p=ro+rd*tw-wc;vec2 q=vec2(dot(p,normalize(vec3(fn.z,0,-fn.x))),p.y);float l=length(q),a=atan(q.y,q.x),px=tw*.00055;vec3 e=vec3(0.);if(l<46.){float n=20.,s=(fract(a/(2.*PI)*n)-.5)/n*2.*PI*l;vec2 nb=vec2((fract(a/(2.*PI)*60.)-.5)/60.*2.*PI*34.,l-34.),nb2=vec2((fract(a/(2.*PI)*60.)-.5)/60.*2.*PI*31.,l-31.);e+=vec3(1.,.36,.55)*(exp(-dot(nb,nb)*2.4)*2.4+exp(-abs(l-34.)*.55)*.20);e+=vec3(.35,.75,1.)*(exp(-dot(nb2,nb2)*2.4)*2.);e+=vec3(1.,.78,.45)*sst(34.,33.,l)*(exp(-abs(s)*2.6)*(.16+.5*exp(-pow((fract(l/3.4)-.5)*3.4,2.)*2.)));vec2 cab=vec2((fract(a/(2.*PI)*n+.5)-.5)/n*2.*PI*36.,l-37.2);e+=mix(vec3(1.,.5,.2),vec3(.4,.8,1.),step(.5,fract(floor(a/(2.*PI)*n+.5)*.5)))*sst(1.7,1.4,length(cab))*.55;}
  float leg=min(abs(q.x-q.y*.42),abs(q.x+q.y*.42));if(q.y<0.&&q.y>-40.)e+=vec3(.10,.08,.09)*sst(.9,.5,leg);if(dot(e,e)>.0004)o.rgb+=e*(o.a<0.?1.:1.),o.a=o.a<0.?-2.:o.a;}
 // lamps on poles and strings of bulbs between the tents
 for(int i=0;i<48;i++){float f=float(i);vec2 r=h2(vec2(f,21.));float a=-1.16+2.28*(f+r.x)/48.,d=150.+190.*r.y;vec3 c=vec3(sin(a)*d,0.,-cos(a)*d);c.y=ground(c.xz,9)+7.;vec3 w=c-ro;float t=dot(w,rd);if(t>0.&&t<mx&&t<bt){float e=length(cross(rd,w));o.rgb+=mix(vec3(1.,.66,.30),vec3(.75,.88,1.),step(.8,r.x))*(exp(-e*e*3.5)*2.4+.034/(e*e*.10+.35)*sst(26.,4.,e));if(o.a>-1.5&&o.a<0.)o.a=-2.;}}
 return o;}
#endif
vec3 col(vec3 ro,vec3 rd){float id,gh,t=hit(ro,rd,9000.,id,gh);vec3 c,W=vec3(0.);float wt=-1.;
#if SCENE==2
 float tw=(-26.-ro.y)/rd.y;if(rd.y<0.&&(t<0.||tw<t)){wt=tw;vec3 p=ro+rd*tw;float rp=(fb(p.xz*vec2(.05,.22),4)-.5)*.030+(n2(p.xz*vec2(.6,2.2))-.5)*.010;rp*=sst(1600.,100.,tw)*.8+.2;vec3 n=normalize(vec3(rp*.5,1.,rp)),r=reflect(rd,n);r.y=abs(r.y);float t2=hit(p+vec3(0,.5,0),r,6000.,id,gh);float F=.04+.96*pow(1.-max(dot(-rd,n),0.),5.);vec3 q=p+r*t2;if(t2<0.)W=sky(r);else{vec3 nn=nrmG(q.xz,2.+t2*.004);{float sh2=max(dot(nn,SUN),0.);W=id>0.?vec3(.010,.022,.022):q.y>210.?vec3(.72,.78,.88)*(SC*sh2+sky(vec3(0,1,0))*1.6):vec3(.03,.045,.04);}W=mix(W,fogC(r),1.-exp(-(t2+tw)*.00034));}
   c=mix(vec3(.004,.010,.018),W,clamp(F*1.0+.34,0.,1.))*.9;c=mix(c,fogC(rd)*.9,(1.-exp(-tw*.00012)));float mist=sst(.44,.75,fb(p.xz*vec2(.0035,.0012),5))*sst(250.,900.,tw);return mix(c,vec3(.30,.40,.52)*.42,mist*.38);}
#endif
 if(t<0.)c=sky(rd);else{vec3 p=ro+rd*t,n=nrmG(p.xz,.5+t*.0016),v=-rd;float sh=shade(p+vec3(0,1.,0)),dif=max(dot(n,SUN),0.);vec3 alb,amb=sky(vec3(0,1,0))*1.3+fogC(vec3(0,0,-1))*.25;
#if SCENE==1
 amb=vec3(.20,.16,.34)*.62;
#endif
  float ao=.55+.45*n.y;
#if SCENE==1
  if(id>0.){float y=clamp((p.y-gh)/TH,0.,1.);n=normalize(mix(n,normalize(vec3(n3(p*1.7)-.5,.5,n3(p*1.7+9.)-.5)),.75));alb=mix(vec3(.040,.055,.030),vec3(.10,.095,.045),n3(p*.8))*(.35+.9*y);dif=max(dot(n,SUN),0.)*.7+.15;}
  else{float s=p.y+6.*(fb(p.xz*.01,4)-.5),b=fb(vec2(s*.11,2.),4),b2=n2(vec2(s*.62,5.)),cr=fb3(p*vec3(.10,.045,.10),5);alb=mix(vec3(.46,.17,.085),vec3(.72,.38,.20),sst(.3,.68,b));alb=mix(alb,vec3(.34,.12,.08),sst(.6,.8,b2)*.6);alb*=.62+.75*cr;float fl=sst(.74,.93,n.y);alb=mix(alb,flats(p.xz,t),fl);ao*=.55+.6*sst(.25,.6,cr);n=normalize(n+(vec3(n3(p*.55),n3(p*.55+3.),n3(p*.55+8.))-.5)*.5*(1.-fl));dif=max(dot(n,SUN),0.);}
  c=alb*(SC*dif*sh+amb*ao*1.7+vec3(.50,.20,.12)*.32*max(-n.y*.3+.4,0.));
  float r=pow(max(dot(rd,SUN),0.),5.);c=mix(c,fogC(rd)*(1.+.5*r),1.-exp(-pow(t*.00026,1.25)*(1.+.8*r)));float vf=exp(-max(p.y+14.,0.)*.045)*(1.-exp(-t*.0011));c=mix(c,fogC(rd)*.95,vf*.6);
#elif SCENE==2
  if(id>0.){float y=clamp((p.y-gh)/TH,0.,1.);n=normalize(mix(n,normalize(vec3(n3(p*1.1)-.5,.6,n3(p*1.1+9.)-.5)),.7));alb=mix(vec3(.018,.036,.028),vec3(.040,.062,.044),id)*(.28+1.*y);dif=max(dot(n,SUN),0.)*.8+.1;}
  else{float cr=fb3(p*vec3(.03,.02,.03),6),sn=sst(.46,.66,n.y+.25*(cr-.5)+.0005*(p.y-300.));alb=mix(vec3(.085,.085,.095),vec3(.17,.165,.17),cr);alb=mix(alb,vec3(.030,.045,.030),sst(230.,90.,p.y)*sst(.6,.8,n.y));alb=mix(alb,vec3(.72,.78,.88),sn*sst(190.,330.,p.y));ao*=.5+.7*cr;}
  c=alb*(SC*dif*sh+amb*ao*2.7);c=mix(c,fogC(rd),1.-exp(-pow(t*.00017,1.2)));float vf=exp(-max(p.y+26.,0.)*.020)*(1.-exp(-t*.0012))*(.45+.8*fb(p.xz*vec2(.0021,.0011)+3.,4));c=mix(c,vec3(.26,.36,.48)*.72,clamp(vf,0.,.88));
#else
  if(id>0.){float y=clamp((p.y-gh)/TH,0.,1.);n=normalize(mix(n,normalize(vec3(n3(p*1.3)-.5,.6,n3(p*1.3+9.)-.5)),.7));alb=mix(vec3(.020,.032,.022),vec3(.036,.048,.030),id)*(.3+y);dif=max(dot(n,SUN),0.)*.8+.1;}
  else alb=mix(vec3(.040,.048,.024),vec3(.075,.070,.036),fb(p.xz*.09,5));
  c=alb*(SC*dif*sh*1.6+amb*ao*2.4+vec3(.85,.40,.17)*.10*max(dot(n,vec3(0,.3,-.95)),0.));c=mix(c,fogC(rd),1.-exp(-pow(t*.00022,1.2)));
#endif
 }
#if SCENE==3
 float ct;vec3 q=city(ro,rd,t<0.?1e5:t+60.,ct);if(ct>0.){float f=1.-exp(-ct*.00006);c=mix(q,fogC(rd),f);}
 // street level: a carpet of small lights running out to the horizon
 if(rd.y<0.&&(ct<0.)){float g=(-45.-ro.y)/rd.y;vec3 p=ro+rd*g;if(g>1050.&&g<9000.&&(t<0.||g<t*1.12)){vec2 u=p.xz/19.,k=floor(u);float rr=h1(k+3.),ro_=step(.93,1.-abs(fract(p.x/62./3.)-.5)*2.*.98)+step(.95,1.-abs(fract(p.z/62./4.)-.5)*2.);vec2 o=fract(u)-.5-(h2(k)-.5)*.6;float a=exp(-dot(o*vec2(1.,g*.0011),o*vec2(1.,g*.0011))*24.);c+=mix(vec3(1.,.55,.2),vec3(.8,.88,1.),step(.7,h1(k+8.)))*a*(step(.62,rr)*.55+ro_*.8)*exp(-g*.00016)*sst(1050.,1300.,g);c+=vec3(.9,.42,.17)*.05*exp(-g*.0002);}}
#endif

#if SCENE==3
 vec4 fl=field(ro,rd,t<0.?1e5:t);if(fl.a>0.)c=fl.rgb;else c+=fl.rgb;
 if(fl.a<0.&&t>0.&&t<420.){vec3 p=ro+rd*t;for(int i=0;i<30;i++){float f=float(i);vec2 r=h2(vec2(f,4.7));float a=-1.12+2.2*(f+.5*r.x)/30.,d=190.+150.*r.y;vec2 q=vec2(sin(a),-cos(a))*d;c+=vec3(1.,.55,.24)*.05*exp(-length(p.xz-q)*.045);}}
#endif
 return c;}
void main(){vec2 F=gl_FragCoord.xy+off;vec3 s=vec3(0.);const int AA=2;for(int j=0;j<AA;j++)for(int i=0;i<AA;i++){vec2 u=(F+vec2(float(i)+.25,float(j)+.25)/float(AA)-.5+.0)/res;float az=(u.x-.5)*AZ,el=mix(EL0,EL1,u.y);vec3 rd=vec3(sin(az)*cos(el),sin(el),-cos(az)*cos(el));
#if SCENE==2
 vec3 ro=vec3(0.,-8.,0.);
#else
 vec3 ro=vec3(0.,ground(vec2(0.),9)+13.,0.);
#endif
 vec3 c=col(ro,rd);c=max(c,0.);c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);s+=pow(clamp(c,0.,1.),vec3(1./2.2));}s/=float(AA*AA);s+=(h1(F)-.5)/255.;O=vec4(s,1.);}

import random,json,subprocess
random.seed(5)
G={
'S':(62,[[[66,106],[54,82],[26,82],[20,74],[24,63],[54,51],[64,36],[60,12],[46,0],[10,0],[-20,-18],[0,20],[38,18],[44,26],[40,35],[10,47],[0,62],[4,88],[18,100],[50,100]]]),
'T':(60,[[[-8,108],[1,79],[20,82],[20,14],[30,-20],[40,14],[40,82],[59,79],[68,108],[44,100],[16,100]]]),
'R':(62,[[[-6,108],[44,100],[60,86],[58,57],[45,45],[70,-18],[43,4],[27,40],[20,40],[20,6],[9,-14],[0,6],[0,88]],[[20,82],[20,58],[34,58],[40,64],[40,76],[36,82]]]),
'A':(70,[[[36,116],[74,-14],[50,4],[45,21],[26,21],[20,4],[-6,-14],[27,90]],[[35.5,72],[29.5,40],[41,40]]]),
'B':(60,[[[-6,108],[42,100],[58,88],[56,62],[47,52],[60,42],[60,14],[44,0],[14,0],[-8,-16],[0,14],[0,88]],[[20,82],[20,60],[30,60],[36,65],[38,76],[34,82]],[[20,42],[20,18],[34,18],[40,24],[40,36],[34,42]]]),
'O':(64,[[[16,100],[32,114],[48,100],[64,84],[64,16],[48,0],[32,-16],[16,0],[0,16],[0,84]],[[24,82],[20,76],[20,24],[24,18],[40,18],[44,24],[44,76],[40,82]]]),
'N':(68,[[[0,92],[-8,108],[20,98],[46,42],[46,94],[56,114],[66,94],[66,12],[88,-20],[48,2],[20,58],[20,6],[10,-16],[0,6]]])}
half=[[0,66],[17,92],[50,158],[57,92],[64,62],[53,60],[61,42],[47,42],[50,26],[34,28],[23,6],[15,-32],[0,-66]]
head=half+[[-x,y] for x,y in half[-2:0:-1]]
eyeR=[[11,40],[38,60],[33,43],[20,36]];earR=[[47,134],[33,98],[49,84]];nose=[[-9,-20],[9,-20],[6,-29],[0,-35],[-6,-29]]
mir=lambda P:[[-x,y] for x,y in P][::-1]
word='STRAYBORN';sy={4:1.34,3:1.2,2:1.1,1:1.02};gap=11
out=[];X=0;pos=[]
def put(P,x,sx,s,yo):return[[x+px*sx,yo+py*s] for px,py in P]
left=word[:4];right=word[5:];cx=0
x=-74
for k,ch in enumerate(reversed(left)):
    d=k+1;w,S=G[ch];s=sy[d];sx=1.0+.05*d;x-=w*sx;out.append([put(P,x,sx,s,-8*(s-1)*4) for P in S]);x-=gap
x=74
for k,ch in enumerate(right):
    d=k+1;w,S=G[ch];s=sy[d];sx=1.0+.05*d;out.append([put(P,x,sx,s,-8*(s-1)*4) for P in S]);x+=w*sx+gap
L=min(p[0] for g in out for p in g[0]);R=max(p[0] for g in out for p in g[0])
# blades sweeping in under the word to meet below the muzzle
bl=[[L+8,-36],[L+120,-46],[-96,-58],[-30,-84],[-110,-69],[L+150,-57],[L+60,-52]]
blades=[bl,mir(bl)]
Yh=lambda P:[[px*1.06,py*1.06+6] for px,py in P]
H=Yh(head);holes=[Yh(earR),Yh(mir(earR)),Yh(nose)];eyes=[Yh(eyeR),Yh(mir(eyeR))]
d=lambda P:'M'+'L'.join(f'{x:.1f} {-y:.1f}' for x,y in P)+'Z'
letters=''.join(d(P) for g in out for P in g);Y=d(H)+''.join(map(d,holes))+''.join(map(d,eyes));E=''.join(map(d,eyes));B=''.join(map(d,blades))
vb=(L-30,-190,R-L+60,300)
json.dump({'letters':letters,'y':Y,'eyes':E,'blades':B,'vb':[round(v) for v in vb]},open('logo.json','w'))
def chips(n):
    s=''
    for _ in range(n):
        a=random.uniform(L,R);b=random.uniform(-150,60);r=random.random()**3*5+.8;s+='M'+'L'.join(f'{a+random.uniform(-1,1)*r*2:.1f} {b+random.uniform(-1,1)*r:.1f}' for _ in range(4))+'Z'
    for _ in range(26):
        a=random.uniform(L,R);b=random.uniform(-130,20);l=random.uniform(14,60);s+=f'M{a:.1f} {b:.1f}l{l:.1f} {-l*.42:.1f}l{-l*.5:.1f} {l*.21+1.3:.1f}Z'
    return s
def svg(bg,full=True):
    v=' '.join(str(round(q,1)) for q in vb)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="{v}" role="img" aria-label="Strayborn"><defs><linearGradient id="sbB" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fbf5e6"/><stop offset=".55" stop-color="#d8cbb0"/><stop offset="1" stop-color="#8d7a62"/></linearGradient><linearGradient id="sbE" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd24a"/><stop offset="1" stop-color="#ff4a10"/></linearGradient><mask id="sbM" maskUnits="userSpaceOnUse" x="{vb[0]}" y="{vb[1]}" width="{vb[2]}" height="{vb[3]}"><rect x="{vb[0]}" y="{vb[1]}" width="{vb[2]}" height="{vb[3]}" fill="#fff"/><path d="{chips(420)}" fill="#000"/></mask></defs>{f'<rect x="{vb[0]}" y="{vb[1]}" width="{vb[2]}" height="{vb[3]}" fill="{bg}"/>' if bg else ''}<g fill="#0a080a" stroke="#0a080a" stroke-width="13" stroke-linejoin="miter" stroke-miterlimit="3"><path d="{letters}"/><path d="{Y}"/><path d="{B}"/></g><g mask="url(#sbM)" fill="url(#sbB)" fill-rule="evenodd"><path d="{B}" fill="#a3141e"/><path d="{letters}"/><path d="{Y}"/></g><path d="{E}" fill="url(#sbE)"/></svg>'''
open('logo.svg','w').write(svg(None));open('logo_dark.svg','w').write(svg('#121015'))
ib=(-100,-200,200,290)
icon=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-125 -185 250 285"><rect x="-125" y="-185" width="250" height="285" fill="#121015"/><path d="{Y}" fill="#e6dac2" fill-rule="evenodd"/><path d="{E}" fill="#ff7a1a"/></svg>'
open('icon.svg','w').write(icon)
subprocess.run('rsvg-convert -w 2000 logo_dark.svg -o logo.png; rsvg-convert -w 2400 logo.svg -o logo_clear.png; rsvg-convert -w 600 icon.svg -o icon.png',shell=True)

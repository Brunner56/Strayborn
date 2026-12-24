#!/bin/bash
# par.sh name cols w 'shot;shot;...' : splits the shots over 3 renderers and joins them  (shots without outer braces, ; between)
cd /tmp/w; v/bin/python - "$@" <<'P'
import sys,json,time,os
from PIL import Image
n,c,w,s=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),[json.loads('{"a":"raccoon",'+q.strip()+'}') for q in sys.argv[4].split(';') if q.strip()]
k=min(3,len(s));P=[];ch=[s[len(s)*i//k:len(s)*(i+1)//k] for i in range(k)];st=[len(s)*i//k for i in range(k)]
for i in range(k):
    L=ch[i];o=f'/tmp/w/_{n}{i}.png'
    for x in(o,o+'.done'):
        if os.path.exists(x):os.remove(x)
    open('/tmp/w/q/t','w').write(json.dumps(dict(out=o,cols=1,w=w,shots=L)));os.rename('/tmp/w/q/t',f'/tmp/w/q/{time.time_ns()}.json');P.append(o)
t=time.time()
while time.time()-t<112 and not all(os.path.exists(o+'.done') for o in P):time.sleep(.4)
im=Image.new('RGB',(w*c,w*((len(s)+c-1)//c)))
for i,o in enumerate(P):
    print(open(o+'.done').read() if os.path.exists(o+'.done') else 'late',end=' ')
    if os.path.exists(o):
        a=Image.open(o)
        for j in range(len(ch[i])):q=st[i]+j;im.paste(a.crop((0,j*w,w,j*w+w)),(q%c*w,q//c*w))
im.thumbnail((1950,1950));im.save(f'/tmp/w/{n}.jpg',quality=88);print(round(time.time()-t))
P

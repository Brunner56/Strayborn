import numpy as np,sys
from PIL import Image,ImageDraw
z=np.load('hstr_all.npz');P,o,sh=z['P'],z['o'],z['s'];W=900
def view(az):
    c,s=np.cos(az),np.sin(az);d=np.array([s,-c,0]);r=np.array([c,s,0]);im=Image.new('RGB',(W,W),(20,20,30));g=ImageDraw.Draw(im);X=(P@r-(-.0)-(.02*c-.03*s))/.32*W+W/2;Y=W/2-(P[:,2]-1.58)/.32*W;D=P@d
    seg=np.concatenate([np.arange(a,b-1) for a,b in zip(o[:-1],o[1:])]);
    for i in seg[np.argsort(D[seg])]:
        q=int(255*min(1,.25+.75*sh[i]));g.line((X[i],Y[i],X[i+1],Y[i+1]),fill=(q,int(q*.92),int(q*.84)),width=1)
    return im
im=Image.new('RGB',(W*3,W));[im.paste(view(a),(i*W,0)) for i,a in enumerate((-.35,1.3,2.6))];im.save('hprev2.jpg')

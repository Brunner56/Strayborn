# the shirt's print, cut clean out of the finished picture and carried on under the jacket's edges -> print.png (alpha), 1460 px/m: x=(u-U0)/S, z=1.297-(v-V0)/S
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
a=np.asarray(Image.open('/home/user/art/e_raccoon.coat.png').convert('RGB')).astype('f4')/255;l=a@np.array([.3,.59,.11],'f4');bg=nd.minimum_filter(nd.gaussian_filter(l,2),25);k=np.clip((l-bg-.13)/.42,0,1)
m=Image.new('L',(752,864),0);ImageDraw.Draw(m).polygon([(290,120),(288,200),(286,235),(276,300),(268,352),(262,400),(262,480),(485,480),(480,400),(466,320),(463,250),(452,200),(449,120)],fill=255);m=nd.gaussian_filter(np.asarray(m)/255.,1.2);k=k*m;k[:170]=0;k[478:]=0
lb,n=nd.label(k>.25);sz=np.bincount(lb.ravel());k*=nd.binary_dilation((sz[lb]>14)&(lb>0),iterations=3)
P=np.zeros((560,560),'f4');oy,ox=130,90;P[:, :]=0;P[0:400,90:560]=k[130:530,200:670]   # canvas: u=ox'-90+200, v=y+130
# wires go on under the flaps: repeat a piece of each arm, moved outwards along it
U=lambda u:u-200+90;Vv=lambda v:v-130;c=(U(372),Vv(312));out=P.copy();yy,xx=np.mgrid[0:560,0:560].astype('f4')
for (u,v) in((286,240),(272,392),(458,248),(470,392)):
    d=np.array([U(u)-c[0],Vv(v)-c[1]],float);L=np.hypot(*d);d/=L;t=(xx-c[0])*d[0]+(yy-c[1])*d[1];s=-(xx-c[0])*d[1]+(yy-c[1])*d[0]
    for j in range(1,3):
        st=26*j;q=nd.map_coordinates(P,[yy-d[1]*st,xx-d[0]*st],order=1);w=(np.abs(s)<11)&(t>L-8+26*(j-1))&(t<L+26*j-8);out=np.where(w,np.maximum(out,q*np.clip((11-np.abs(s))/3,0,1)),out)
Image.fromarray((out*255).astype('u1')).save('/tmp/w/print.png')

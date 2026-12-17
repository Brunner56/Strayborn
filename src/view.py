import asyncio,json,sys,base64,io
from PIL import Image
from playwright.async_api import async_playwright
L=json.loads(open(sys.argv[1]).read());W,HH=int(sys.argv[3]),int(sys.argv[4]);cols=int(sys.argv[5])
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=await b.new_page(viewport={'width':1300,'height':950},device_scale_factor=1.5);errs=[];pg.set_default_timeout(120000)
    pg.on('pageerror',lambda e:errs.append(str(e)+str(e.stack)[:500]));pg.on('console',lambda m:m.type=='error' and 'ERR_' not in m.text and len(errs)<6 and errs.append(m.text[:900]))
    await pg.goto((sys.argv[6] if len(sys.argv)>6 else 'file://'+__import__('os').path.abspath('test.html')));E=pg.evaluate;await E("T.ev('X3.lock=true');T.ev(\"cur='x'\")")
    await E("a=>document.body.insertAdjacentHTML('beforeend',`<div id=zz style='position:fixed;left:0;top:0;width:${a[0]}px;height:${a[1]}px;z-index:99'></div>`)",[W,HH])
    sh=Image.new('RGB',(W*cols,HH*((len(L)+cols-1)//cols)))
    for i,q in enumerate(L):
      u=await E("""async q=>{const X=T.ev('X3'),eq={...T.ev('fresh')(q.a),...q.e},ch={animal:q.a,eq},pt=q.p||'g';X.studio(document.getElementById('zz'),ch,{part:pt,yaw:0,zoom:'',v:0});await new Promise(r=>setTimeout(r,q.w||(window.__n=(window.__n||0)+1,window.__n===1?32000:13000)));for(let i=0;i<(q.n||3);i++)X.studio(document.getElementById('zz'),ch,{part:pt,yaw:q.y??-.25,zoom:q.z||'',v:0});return document.getElementById('gl').toDataURL('image/jpeg',.93)}""",q)
      im=Image.open(io.BytesIO(base64.b64decode(u.split(',')[1])));im=im.resize((W,HH));sh.paste(im,(i%cols*W,i//cols*HH))
    sh.save(sys.argv[2]);print(errs);await b.close()
asyncio.run(main())

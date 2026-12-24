import asyncio,json,os,base64,io,time
from PIL import Image
from playwright.async_api import async_playwright
SRC='/home/user/Strayborn/src/';Q='/tmp/w/q/'
os.makedirs(Q,exist_ok=True)
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=None;ver=0
    while True:
      f=[x for x in sorted(os.listdir(Q)) if x.endswith('.json')]
      if not f:await asyncio.sleep(.5);continue
      
      me=Q+'c'+str(os.getpid())
      try:os.rename(Q+f[0],me)
      except OSError:continue
      j=json.load(open(me));errs=[];t0=time.time()
      try:
        V=os.path.getmtime(SRC+'test.html')
        if pg is None or V!=ver:
          ver=V
          if pg:await pg.close()
          pg=await b.new_page(viewport={'width':1100,'height':1100});pg.set_default_timeout(170000)
          pg.on('pageerror',lambda e:errs.append(str(e)[:400]));pg.on('console',lambda m:m.type=='error' and 'ERR_' not in m.text and errs.append(m.text[:900]))
          s=open(SRC+'test.html',encoding='utf8').read();k="{e:[0,y+(Z==='feet'?.5:.15)";assert k in s
          s=s.replace(k,"window.CAM||"+k,1);open(SRC+f'testcam{os.getpid()}.html','w',encoding='utf8').write(s)
          await pg.goto('http://localhost:8123/testcam'+str(os.getpid())+'.html'+j.get('qs',''))
          await pg.evaluate("T.ev('X3.lock=true');T.ev(\"cur='x'\");document.body.insertAdjacentHTML('beforeend',`<div id=zz style='position:fixed;left:0;top:0;width:900px;height:900px;z-index:99'></div>`)")
        W=j.get('w',900);cols=j.get('cols',2);L=j['shots'];im=Image.new('RGB',(W*cols,W*((len(L)+cols-1)//cols)))
        for i,q in enumerate(L):
          u=await pg.evaluate("""async q=>{const X=T.ev('X3'),z=document.getElementById('zz'),ch={animal:q.a||'fox',eq:{...T.ev('fresh')(q.a||'fox'),...q.e}},pt=q.p||'s';const o={part:pt,yaw:q.y||0,zoom:q.z||'',v:0};window.CAM=null;const c=q.c;if(c){const a=(c[0])*Math.PI/180,el=c[1]*Math.PI/180,d=c[3]||1.2,t=c[2];window.CAM={e:[t[0]+Math.sin(a)*Math.cos(el)*d,t[1]+Math.sin(el)*d,t[2]+Math.cos(a)*Math.cos(el)*d],a:t,f:(c[4]||30)*Math.PI/180}}
           for(let i=0;i<200;i++){X.studio(z,ch,o);if(z.dataset.busy!=='1')break;await new Promise(r=>setTimeout(r,500))}if(q.n){/* run the clock by hand, for trails, smoke and sparks */const R=performance.now.bind(performance);let b=R();performance.now=()=>b;for(let i=0;i<q.n;i++){b+=q.ms||40;X.studio(z,ch,o)}performance.now=R}else if(q.tm){const R=performance.now;for(let i=0;i<8;i++){const b=q.tm*1000-(7-i)*50;performance.now=()=>b;X.studio(z,ch,o)}delete performance.now;if(performance.now()===q.tm*1000)performance.now=R}else for(let i=0;i<2;i++)X.studio(z,ch,o);return document.getElementById('gl').toDataURL('image/jpeg',.95)}""",q)
          im.paste(Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).resize((W,W)),(i%cols*W,i//cols*W))
        im.save(j['out'])
      except Exception as e:errs.append(repr(e)[:800]);pg=None
      open(j['out']+'.done','w').write(json.dumps([errs,round(time.time()-t0)]))
asyncio.run(main())

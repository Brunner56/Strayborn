import asyncio,sys
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required'])
    for f,g in[('test.html','high'),('test.html','low')]:
      pg=await b.new_page(viewport={'width':900,'height':560});pg.set_default_timeout(120000);E=pg.evaluate
      await pg.goto('file://'+__import__('os').path.abspath(f));await E("g=>{T.S.set.gfx='classic';window.requestAnimationFrame_=requestAnimationFrame}",g)
      await E("g=>{T.S.set.gfx=g;T.ev(\"X3.lock=true\")}",g);await E("T.ev(\"S.set.n=1;start({song:'s2',crew:line(S.set),bot:true,venue:4,quit(){},done(){}})\");0")
      await pg.wait_for_function("T.G&&!T.G.loading")
      r=await E("""async()=>{window.requestAnimationFrame=()=>0;await new Promise(r=>setTimeout(r,1500));const gl=document.getElementById('gl').getContext('webgl2'),px=new Uint8Array(4);let tr=0;const a=gl.drawElements.bind(gl),b=gl.drawArraysInstanced.bind(gl),c=gl.drawElementsInstanced.bind(gl);gl.drawElements=(m,n,...r)=>{tr+=n/3;a(m,n,...r)};gl.drawArraysInstanced=(m,f,n,k)=>{tr+=(m===5?n-2:n/3)*k;b(m,f,n,k)};gl.drawElementsInstanced=(m,n,t,o,k)=>{tr+=n/3*k;c(m,n,t,o,k)};const out=[];for(let i=0;i<3;i++){tr=0;const t=performance.now();T.ev('X3.game(20,40)');gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px);out.push(Math.round(performance.now()-t))}return[out,Math.round(tr/1e3)+'k triangles']}""")
      print(f,g,r,flush=True);await pg.close()
    await b.close()
asyncio.run(main())

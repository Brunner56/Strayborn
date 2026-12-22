import asyncio,sys,base64,io,time
from PIL import Image
from playwright.async_api import async_playwright
sc,W,H,out=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
az,e0,e1=[float(x) for x in (sys.argv[5] if len(sys.argv)>5 else '2.27,-.21,.576').split(',')]
g=open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'terrain.glsl')).read().replace('precision highp float;','#define SCENE %d\n#define AZ %f\n#define EL0 %f\n#define EL1 %f\nprecision highp float;'%(sc,az,e0,e1),1)
JS='''async([g,W,H])=>{const T=256,c=document.createElement('canvas');c.width=c.height=T;const gl=c.getContext('webgl2',{preserveDrawingBuffer:true}),p=gl.createProgram();for(const[t,s]of[[gl.VERTEX_SHADER,`#version 300 es
void main(){gl_Position=vec4(vec2(gl_VertexID&1,gl_VertexID>>1)*4.-1.,0.,1.);}`],[gl.FRAGMENT_SHADER,g]]){const h=gl.createShader(t);gl.shaderSource(h,s);gl.compileShader(h);if(!gl.getShaderParameter(h,gl.COMPILE_STATUS))return gl.getShaderInfoLog(h);gl.attachShader(p,h)}gl.linkProgram(p);gl.useProgram(p);window.R={gl,p,c,T,W,H};return'ok'}'''
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-gpu-watchdog']);pg=await b.new_page();pg.set_default_timeout(0)
    r=await pg.evaluate(JS,[g,W,H]);
    if r!='ok':print(r);return
    im=Image.new('RGB',(W,H));t0=time.time()
    for y in range(0,H,256):
      for x in range(0,W,256):
        u=await pg.evaluate("([x,y])=>{const{gl,p,c,W,H,T}=R;gl.viewport(0,0,T,T);gl.uniform2f(gl.getUniformLocation(p,'res'),W,H);gl.uniform2f(gl.getUniformLocation(p,'off'),x,y);gl.drawArrays(gl.TRIANGLES,0,3);return c.toDataURL('image/png')}",[x,y])
        t=Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB');im.paste(t,(x,H-y-256))
    im.save(out,quality=92);print(out,round(time.time()-t0),'s')
    await b.close()
asyncio.run(main())

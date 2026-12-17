import asyncio,json,base64,struct
from playwright.async_api import async_playwright
LRC="[ar:Test]\n[00:04.00]Paper boats are <notatag> rolling by\n[00:08.50]Counting every yellow light\n[00:13.00]\n[00:20.00][00:30.00]Hold the line and hum along\n[00:24.00]<00:24.00>One <00:24.60>two <00:25.20>three"
def fr(i,d):return i.encode()+struct.pack('>I',len(d))+b'\0\0'+d
def syn(n):return bytes([(n>>21)&127,(n>>14)&127,(n>>7)&127,n&127])
body=fr('TIT2',b'\x01'+'Mr. Möbius'.encode('utf-16'))+fr('TPE1',b'\x00Some Band')+fr('USLT',b'\x01eng'+'d'.encode('utf-16')+b'\0\0'+'First line\nSecond line'.encode('utf-16'))
id3=b'ID3\x03\0\0'+syn(len(body))+body+b'\0'*20
sy=b'\x00eng\x02\x01x\0'+b''.join(t+b'\0'+struct.pack('>I',ms) for t,ms in[(b'Hel',1000),(b'lo',1500),(b'\nWorld',2000)]);id4=b'ID3\x03\0\0'+syn(len(fr('SYLT',sy)))+fr('SYLT',sy)
vc=lambda s:struct.pack('<I',len(s))+s
com=vc(b'v')+struct.pack('<I',2)+vc('TITLE=Flac Song'.encode())+vc(b'LYRICS=[00:01.00]hi there');flac=b'fLaC'+b'\x84'+struct.pack('>I',len(com))[1:]+com
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--autoplay-policy=no-user-gesture-required'])
    c=await b.new_context(viewport={'width':1400,'height':800});pg=await c.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)+str(e.stack)[:300]))
    hits=[]
    async def route(r):
      hits.append(r.request.url);n=len(hits)
      body=[] if 'q=' in r.request.url else [{"duration":200,"syncedLyrics":None,"plainLyrics":"Plain one\nPlain two"},{"duration":78 if MODE[0] else 300,"syncedLyrics":LRC,"plainLyrics":"Paper\nBoats"}]
      await r.fulfill(status=200,headers={'Access-Control-Allow-Origin':'*'},content_type='application/json',body=json.dumps(body))
    MODE=[1];await pg.route('https://lrclib.net/**',route)
    await pg.goto('file://'+__import__('os').path.abspath('test.html'));await pg.evaluate("T.S.set.gfx='classic'");E=pg.evaluate
    for n,x in(('id3',id3),('sylt',id4),('flac',flac)):print(n,await E("s=>JSON.stringify(T.ev('tagsOf')(Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer))",base64.b64encode(x).decode()))
    wav=await E("""async()=>{T.ev('audio()');const r=await T.ev("loadSong('s2',null,true)"),s=r.stems,L=s.g.length,o=new Int16Array(L);for(let i=0;i<L;i++){let v=0;for(const k in s)v+=s[k].getChannelData(0)[i]*(k==='v'?1:.35);o[i]=Math.max(-1,Math.min(1,v))*20000}let b='';const u=new Uint8Array(o.buffer);for(let i=0;i<u.length;i+=8192)b+=String.fromCharCode(...u.subarray(i,i+8192));return btoa(b)}""")
    d=base64.b64decode(wav);W=b'RIFF'+struct.pack('<I',36+len(d))+b'WAVEfmt '+struct.pack('<IHHIIHH',16,1,1,44100,88200,2,16)+b'data'+struct.pack('<I',len(d))+d
    await pg.click('[data-go=songs]')
    await pg.set_input_files('#file',[{'name':'Some Band - Mr. Boat.wav','mimeType':'audio/wav','buffer':W},{'name':'Some Band - Mr. Boat.lrc','mimeType':'text/plain','buffer':LRC.encode()},{'name':'Nope.lrc','mimeType':'text/plain','buffer':b'x'}])
    await pg.wait_for_selector('#sList .row',timeout=60000);await pg.wait_for_timeout(500);print('add:',await pg.inner_text('#dropMsg'),'|',(await pg.inner_text('#sList')).replace('\n',' '))
    await pg.click('[data-ly]');print('page:',await pg.inner_text('#yMsg'));
    await pg.click('#yPlay');await pg.wait_for_timeout(3600);print('preview:',await pg.inner_text('#yNow'),'/',(await pg.inner_text('#yNext')).replace('\n',' / '));await pg.click('#yLate');print((await pg.input_value('#yText')).split('\n'));await pg.click('#yEarly');await pg.click('#yPlay')
    # plain -> tap
    MODE[0]=0;await pg.click('#yFind');await pg.wait_for_timeout(400);print('find diff length:',await pg.inner_text('#yMsg'),repr(await pg.input_value('#yText')))
    await pg.click('#yRec');await pg.wait_for_timeout(1500);await pg.keyboard.press('Space');await pg.wait_for_timeout(300);await pg.screenshot(path='ly1.png');await pg.wait_for_timeout(700);await pg.keyboard.press('Space');await pg.wait_for_timeout(200);print('tapped:',repr(await pg.input_value('#yText')),await pg.inner_text('#yMsg'))
    MODE[0]=1;await pg.click('#yFind');await pg.wait_for_timeout(400);print('find:',await pg.inner_text('#yMsg'))
    await pg.reload();await E("T.S.set.gfx='classic'");await pg.wait_for_timeout(500);await pg.click('[data-go=songs]');print('persist:',(await pg.inner_text('#sList small')).replace('\n',' '),'url',hits[0])
    ready=lambda:pg.wait_for_function("T.G&&!T.G.loading",timeout=90000)
    async def play(n,parts,song,at,shot):
      await E("T.ev('show(\"quick\")')");await pg.click(f'#qCrew [data-n="{n}"]')
      for i,x in enumerate(parts):await pg.select_option(f'#qCrewp{i}',x)
      if not await pg.is_checked('#qBot'):await pg.check('#qBot')
      await pg.locator(f'[data-play^={song}]').first.click();await ready();await E(f"T.G.t0=T.ev('ac.currentTime')-{at}");await pg.wait_for_timeout(1200);await pg.screenshot(path=shot)
      print(shot,await E("[T.G.ly.length,T.G.P.map(p=>p.notes.length).join()]"));await pg.keyboard.press('Escape');await pg.click('#quit')
    await play(1,'g','u',8,'l1.png');await play(2,'gd','s2',11,'l2.png');await play(2,'gv','u',8,'l3.png')
    await pg.set_viewport_size({'width':390,'height':780});await play(1,'g','u',8,'l4.png');await play(3,['g','b','d'],'s2',11,'l5.png')
    print('errs',errs);await b.close()
asyncio.run(main())

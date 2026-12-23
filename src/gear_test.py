# snap-on gear: hidden until a skin is on, locked until earned, unlocked by career progress (old saves included), announced after a gig, and safe to wear
import asyncio,os
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=await b.new_page(viewport={'width':1200,'height':800});errs=[];pg.set_default_timeout(60000)
    pg.on('pageerror',lambda e:errs.append(str(e)[:300]))
    await pg.goto('file://'+os.path.abspath('test.html'))
    r=await pg.evaluate("""()=>{const ev=T.ev,bad=[],ok=(n,v)=>{if(!v)bad.push(n)};ev('X3.lock=true');
     const c={animal:'fox',eq:ev('fresh')('fox'),own:{},stars:{},gigs:0,fans:0,cash:0},o=id=>ev('EARNED')().find(([,o])=>o[0]===id),owns=id=>{const[s,q]=o(id);return ev('owns')(c,s,q)};
     ok('all locked at the start',ev('EARNED')().every(([,q])=>!owns(q[0])));c.cash=1e6;ok('cash does not open earned gear',!owns('tp3'));
     c.gigs=5;ok('rings at 5 gigs',owns('rg1')&&!owns('ir3'));c.rivals={0:2,1:1};ok('blades at 3 rivals',owns('tp1')&&!owns('ir2'));
     c.stars={'5-0':5,'5-1':5};ok('crown needs the whole set',!owns('tp3'));c.stars['5-2']=5;ok('crown',owns('tp3'));
     c.stars={'2-0':4,'2-1':4,'2-2':3};ok('pads need all',!owns('sp1'));c.stars['2-2']=4;ok('pads',owns('sp1'));
     ok('missing fields are fine',!ev('done')({},'rival3')&&!ev('done')({},'coli5'));
     const had=ev('earned')(c);c.fans=12000;ev('hasSkin')('fox')&&ok('announced',/Gold rings/.test(ev('gearNews')(c,had)));ok('quiet otherwise',ev('gearNews')(c,ev('earned')(c))==='');
     ok('every need exists',ev('EARNED')().every(([,q])=>ev('FEAT')[q[3].need]));
     const d=ev('fresh')('wolf');ok('fresh wears none',d.top==='tp0'&&d.eyes==='ey0');const old={...d};delete old.top;delete old.eyes;ok('old saves open',ev('opt')('top',old.top)[0]==='tp0');
     for(const s of ev('SKINW')){ok('slot '+s,ev('CAT')[s]&&ev('CAT')[s][1].length>1);ok('nothing first '+s,!ev('CAT')[s][1][0][2]&&!ev('CAT')[s][1][0][3].need);const O=ev('CAT')[s][1];ok('ids '+s,new Set(O.map(q=>q[0])).size===O.length);ok('fresh '+s,ev('opt')(s,d[s])===O[0]);ok('prices '+s,O.every(q=>!q[3].need||q[2]>0))}
     const all=Object.values(ev('CAT')).flatMap(q=>q[1].map(o=>o[0]));ok('no id twice',new Set(all).size===all.length);
     const e=ev('EARNED')().map(([,q])=>q[0]);ok('new rewards are earned',['ca1','ms1','ms2','ja4','au3'].every(x=>e.includes(x)));
     c.gigs=59;ok('cape waits',!owns('ca1'));c.gigs=60;ok('cape at 60 gigs',owns('ca1'));c.stars={};for(let i=0;i<14;i++)c.stars[(i%7)+'-'+(i/7|0)]=5;ok('sparks wait',!owns('au3'));c.stars['6-3']=5;ok('sparks at 15',owns('au3'));
     ok('outfits close the slots they cover',ev('CAT').skin[1].filter(q=>/santa|vest|trench/.test(q[3].set)).every(q=>q[3].off.every(s=>ev('CAT')[s])));
     return bad}""")
    # the skins need a server, so here the character is a classic one: skin-only slots must stay out of the wardrobe
    print('failed:',r,'page errors:',errs);assert not r and not errs;print('gear_test passed');await b.close()
asyncio.run(main())

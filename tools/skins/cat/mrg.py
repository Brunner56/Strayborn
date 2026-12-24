import json,sys
rd=lambda p:(lambda t:json.loads(t[t.index('{'):t.rindex('}')+1]))(open(p).read())
a=rd('headfit_prev.js');b=rd('hf_new.js');a['cat_punk']=b['cat_punk']
src=open('headfit_prev.js').read();open('/home/user/Strayborn/src/headfit.js','w').write(src[:src.index('{')]+json.dumps(a,separators=(',',':'))+';\n')

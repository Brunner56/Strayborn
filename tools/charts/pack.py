import json
META={'Rush_to_Victory':{'a':'Strayborn theme · Punk rock','secs':[['Intro',0],['Riff',4],['Verse',12],['Chorus',20],['Lead',28],['Break',36],['Final chorus',41],['Outro',57]]},
'Menu_Screen_Rock':{'a':'Strayborn theme · Hard rock','secs':[['Intro',0],['Build',8],['Verse',16],['Hook',24],['Lead',32],['Verse',40],['Hook',48],['Lead',56],['Bridge',64],['Solo',72],['Final hook',82],['Breakdown',91],['Outro',99]]}}
for s,m in META.items():
  P=json.load(open(f'{s}_plan.json'));B=P['beats'];secs=[]
  for i,(n,bar) in enumerate(m['secs']):
    a=max(0,B[bar*4]);e=B[m['secs'][i+1][1]*4] if i+1<len(m['secs']) else P['dur']
    secs.append({'n':n,'a':round(a,3),'b':round(e,3)})
  P['ev']['v']=[]  # instrumentals: nothing to sing
  for e in P['ev']['g']+P['ev']['r']+P['ev']['b']:
    if e.get('d',0)<.05:e.pop('d',None)
    if not e.get('c'):e.pop('c',None)
  json.dump({'lyrics':False,'a':m['a'],'secs':secs,'plan':P},open(f'/home/user/strayborn/src/charts/{s}.json','w'),separators=(',',':'))

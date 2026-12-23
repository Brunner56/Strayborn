import json
S=" Hand-painted heavy metal jacket back art, aged screen print with thick ink lines, bold graphic illustration, bone white, blood red and burnt orange on solid pure black background, centered, symmetrical, intricate engraved shading, worn cracked paint. No text, no letters, no border, no watermark."
A={'skull':"A roaring wolf skull wreathed in tall flames, two crossed electric guitars behind it, wide emblem.",
'moth':"A death's-head hawk moth with huge spread wings, a human skull on its back, crescent moon above, thorny roses below.",
'reaper':"A hooded grim reaper skeleton playing an electric guitar shaped like a scythe, tattered cloak, embers rising.",
'krampus':"A front-facing horned goat demon skull with long curled horns, chains hanging from the horns, flames behind.",}
json.dump([dict(out=f'/tmp/ai/ba_{k}.png',refs=[],w=768,h=768,seed=11,prompt=v+S) for k,v in A.items()],open('ba.json','w'))

import torch,sys,time
from PIL import Image
from diffusers import Flux2KleinPipeline
torch.set_num_threads(3)
p=Flux2KleinPipeline.from_pretrained('klein',text_encoder=None,tokenizer=None,torch_dtype=torch.bfloat16)
o=torch.load('oemb.pt');O='/mnt/project-files/strayborn-outfits/'
A=Image.open('B_white.png').convert('RGB').resize((768,1344),3)
R={'S':'fox_santa/fox_santa_c.png','V':'fox_vest/fox_vest_d.png','T':'fox_trench/fox_trench_d.png'}
for a in sys.argv[1:]:
  k,s=a[0],int(a[1:]);t=time.time();B=Image.open(O+R[k]).convert('RGB').crop((100,230,732,1248)).resize((512,832),3)
  p(image=[A,B],prompt_embeds=o[k],height=1344,width=768,num_inference_steps=4,guidance_scale=1.0,generator=torch.Generator().manual_seed(s)).images[0].save(f'om_{a}.png');print(a,round(time.time()-t),flush=True)

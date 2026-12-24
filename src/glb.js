/* ---------- GLB characters: skinned models made in Blender, driven by the game's own rig ----------
   A character is a body (split into regions) plus gear pieces, every file skinned to the same skeleton.
   Gear lists the body regions it covers; those regions are not drawn, so nothing pokes through.
   Retargeting: each model joint is mapped onto a game bone. A[j] carries the model's rest pose into the
   game's bind pose (limbs are fitted bone by bone, so the hands land where the rig puts them), and the
   skin matrix each frame is just the game bone's matrix times A[j]. */
const GLBX=(()=>{
 const TY={5126:[4,'getFloat32'],5125:[4,'getUint32'],5123:[2,'getUint16'],5122:[2,'getInt16'],5121:[1,'getUint8'],5120:[1,'getInt8']},NC={SCALAR:1,VEC2:2,VEC3:3,VEC4:4,MAT4:16};
 const parse=buf=>{const dv=new DataView(buf),jl=dv.getUint32(12,true),J=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,20,jl))),bo=20+jl+8;
  const acc=i=>{const a=J.accessors[i],v=J.bufferViews[a.bufferView],[sz,fn]=TY[a.componentType],n=NC[a.type],st=v.byteStride||sz*n,o0=bo+(v.byteOffset||0)+(a.byteOffset||0),out=new Float32Array(a.count*n),nm=a.normalized?{1:255,2:65535}[sz]*(fn.includes('Int')&&!fn.includes('Uint')?.5:1):1;
   if(st===sz*n&&o0%sz===0){const C={5126:Float32Array,5125:Uint32Array,5123:Uint16Array,5122:Int16Array,5121:Uint8Array,5120:Int8Array}[a.componentType],v=new C(buf,o0,a.count*n);if(nm===1){out.set(v);return out}for(let i=0;i<v.length;i++)out[i]=v[i]/nm;return out}
   for(let k=0;k<a.count;k++)for(let c=0;c<n;c++)out[k*n+c]=dv[fn](o0+k*st+c*sz,true)/nm;return out};
  const sk=J.skins[0],names=sk.joints.map(i=>J.nodes[i].name),par=sk.joints.map(i=>sk.joints.findIndex(k=>(J.nodes[k].children||[]).includes(i))),ibm=acc(sk.inverseBindMatrices),meshes={};
  for(const nd of J.nodes){if(nd.mesh==null)continue;J.meshes[nd.mesh].primitives.forEach((p,k)=>{const A=p.attributes;meshes[nd.name+(k?'#'+k:'')]={pos:acc(A.POSITION),nrm:acc(A.NORMAL),uv:acc(A.TEXCOORD_0),jt:acc(A.JOINTS_0),wt:acc(A.WEIGHTS_0),kind:A._KIND!=null?(n=>acc(A._KIND).filter((_,i)=>i%n===0))(NC[J.accessors[A._KIND].type]):null,seam:A._SEAM!=null?(n=>acc(A._SEAM).filter((_,i)=>i%n===0))(NC[J.accessors[A._SEAM].type]):null,idx:Uint32Array.from(acc(p.indices)),mat:p.material||0}})}
  const blob=t=>{if(!t)return null;const im=J.images[J.textures[t.index].source],v=J.bufferViews[im.bufferView];return new Blob([new Uint8Array(buf,bo+(v.byteOffset||0),v.byteLength)],{type:im.mimeType})};
  // per material: base colour, normal map, and ORM (occlusion R, roughness G, metallic B, as Blender writes it into metallicRoughnessTexture)
  const mats=(J.materials||[{}]).map(mt=>{const pb=mt.pbrMetallicRoughness||{};return{img:blob(pb.baseColorTexture),nrm:blob(mt.normalTexture),orm:blob(pb.metallicRoughnessTexture||mt.occlusionTexture),ao:!!mt.occlusionTexture}});
  const H=J.extras?.hair,hv=H&&J.bufferViews[H.view],hair=H?{...H,buf:buf.slice(bo+(hv.byteOffset||0),bo+(hv.byteOffset||0)+hv.byteLength)}:null; // long hair, strand by strand (see locks in gfx2.js)
  return{names,par,ibm,meshes,mats,hair}};
 const b64=s=>{const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return u.buffer};
 // one interleaved buffer in the layout the skinned shader reads (see skinVao): p n c m i0(uv,0,1) joints weights
 const upload=(m,gloss,lay,zone,gr)=>{const n=m.pos.length/3,D=new ArrayBuffer(n*72),F=new Float32Array(D),U=new Uint8Array(D);
  for(let i=0;i<n;i++){const f=i*18;F[f]=m.pos[i*3];F[f+1]=m.pos[i*3+1];F[f+2]=m.pos[i*3+2];F[f+3]=m.nrm[i*3];F[f+4]=m.nrm[i*3+1];F[f+5]=m.nrm[i*3+2];if(gr){F[f+6]=gr.col[i*3];F[f+7]=gr.col[i*3+1];F[f+8]=gr.col[i*3+2]}else F[f+6]=F[f+7]=F[f+8]=1;F[f+9]=0;F[f+10]=gloss;F[f+11]=gr?.mane?gr.mane[i]:0;F[f+12]=m.uv[i*2];F[f+13]=m.uv[i*2+1];F[f+14]=lay?lay[i]:zone?-zone[i*2]:0;if(zone)F[f+9]=zone[i*2+1];F[f+15]=1;
   const w=[0,1,2,3].map(k=>m.wt[i*4+k]),s=w.reduce((a,b)=>a+b,0)||1,q=w.map(x=>Math.round(x/s*255));q[q.indexOf(Math.max(...q))]+=255-q.reduce((a,b)=>a+b,0);for(let k=0;k<4;k++){U[i*72+64+k]=m.jt[i*4+k];U[i*72+68+k]=q[k]}}
  const vb=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.bufferData(gl.ARRAY_BUFFER,D,gl.STATIC_DRAW);const V=skinVao(vb,m.idx);if(!gr)return{...V,vb,ready:1};const kb=gl.createBuffer();gl.bindVertexArray(V.vao);gl.bindBuffer(gl.ARRAY_BUFFER,kb);gl.bufferData(gl.ARRAY_BUFFER,gr.k,gl.STATIC_DRAW);gl.enableVertexAttribArray(8);gl.vertexAttribPointer(8,4,gl.UNSIGNED_BYTE,true,0,0);gl.bindVertexArray(null);return{...V,vb,kb,h:hairVao(gr.hair),ready:1}};
 // characters cut from the same sheet carry identical images: each picture is uploaded once and shared (4K maps are ~85 MB apiece on the card)
 const TX=new Map(),hash=async b=>{const a=new Uint8Array(await b.arrayBuffer()),u=new Uint32Array(a.buffer,0,a.length>>2);let h=2166136261,g=5381;for(let i=0;i<u.length;i++){h=Math.imul(h^u[i],16777619);g=(Math.imul(g,33)+u[i])|0}for(let i=u.length*4;i<a.length;i++)h=Math.imul(h^a[i],16777619);return a.length+'_'+(h>>>0)+'_'+(g>>>0)};
 const texture=async blob=>{const k=await hash(blob);let e=TX.get(k);if(!e){e={k,n:0,p:texUp(blob)};TX.set(k,e);e.p.then(t=>e.t=t,()=>TX.delete(k))}e.n++;return e.p};
 const drop=t=>{for(const[k,e]of TX)if(e.t===t&&--e.n<=0){gl.deleteTexture(t);TX.delete(k)}};
 const texUp=async blob=>{let bm=await createImageBitmap(blob);const mx=Math.min(gl.getParameter(gl.MAX_TEXTURE_SIZE),8192);if(bm.width>mx||bm.height>mx){const k=mx/Math.max(bm.width,bm.height);bm=await createImageBitmap(blob,{resizeWidth:Math.floor(bm.width*k),resizeHeight:Math.floor(bm.height*k),resizeQuality:'high'})}const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,bm);bm.close?.();gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);const an=gl.getExtension('EXT_texture_filter_anisotropic');if(an)gl.texParameterf(gl.TEXTURE_2D,an.TEXTURE_MAX_ANISOTROPY_EXT,8);return t};
 const cache={};
 /* Layering, so clothes never show through each other in game poses.
    LAYER: per-vertex draw priority. A sleeve meets the jacket's own side panel in the armpit when the arm hangs
    down from the A-pose rest; the skinned shader nudges priority vertices toward the camera (by up to ~1.2 cm in
    depth only, never on screen), so the sleeve cleanly wins that fold instead of both surfaces flickering through each other.
    tuck(): a garment worn under another (shirt under jacket) takes the outer garment's skin weights wherever it is
    covered, and sits a few mm further in, so it folds with the jacket in every pose instead of poking out. */
 const sst=(a,b,x)=>{const t=Math.min(1,Math.max(0,(x-a)/(b-a)));return t*t*(3-2*t)};
 // leather pieces: soft, broad sheen broken up by a fine grain, blurred reflections (sharp lobes made the jacket read as vinyl)
 const LEATHER=new Set(['jacket']);
 // which part of a skin a vertex belongs to, for the locker's colour jobs: [coat, jacket] weights per vertex.
 // coat 1 = head and tail (all fur), .5 = arms (fur only where the texture is warm: gloves and bracers share those bones); jacket ends at the rolled-up cuffs and above the belt
 // open = half the width of the shirt showing between the lapels, which keeps its own colour
 // outfits: clothes made for an existing skin. They bring the body from the neck down; the head, tail and hands stay the original's
 const OUTFIT=Object.fromEntries(['santa','vest','trench'].flatMap(s=>['fox','wolf','meerkat'].map(a=>[a+'_'+s,{of:a+'_punk',...(a!=='meerkat'||s==='santa'?{arm:.86}:{arm:.82,bare:s==='vest'?.93:.9})}])));
 const OPEN={fox_punk:.066,wolf_punk:.088,meerkat_punk:.07,bear_punk:.075,rabbit_punk:0,panther_punk:.085,cat_punk:0,raccoon_punk:.08};
 // hem: height the jacket ends at, so its colour stops short of the belt
 const HEM={fox_punk:.985,wolf_punk:1.045,meerkat_punk:.906,bear_punk:.9,rabbit_punk:1.0,panther_punk:.96,cat_punk:1.06,raccoon_punk:.91};
 // jackets whose ribbed hem hangs over the hips: [half the gap between the fronts low down, height below which that counts, height the hem ends at the back]
 const LONG={meerkat_punk:[.112,.985,.922]};
 // broad animals. fy: where the locker's face camera looks; sw: how much further out than the game's own skeleton their arms are rooted; mz: how far the mouth stands out; my: height of the mouth; thick: a long coat that has to slope under a hat's brim;
 // shk: how much of the upper arm's turn the shoulder takes along (.25 for the others; a vest hung on the ribs wants less);
 // grip: where a drumstick lies in a hand bigger than the game's own (between his thumb and fingertips);
 // leg, hy and dn: shorter legs, hip joints lower on the body, and how far the rest of the body comes down on them when standing
 // _SEAM: how far a point is from the edge of a sleeveless jacket's armhole, in metres (+ = jacket), so its dye ends in a smooth line and not at the nearest triangle
 const SEAM=d=>Math.max(0,Math.min(1,.5+d/.010));
 const BROAD={bear_punk:{thick:1,sw:.05,shk:.08,mz:.26,leg:.80,hy:-.037,dn:.16,fy:-.25,grip:[0,.153,.057]},
  // narrow shoulders: a negative sw roots the arms further in
  rabbit_punk:{thick:1,sw:-.020,shk:.10,mz:.145,my:1.525},
  panther_punk:{mz:.185,my:1.572},
  cat_punk:{thick:1,sw:-.020,shk:.10,mz:.150,my:1.500},

  raccoon_punk:{mz:.235,my:1.525}};
 const ZONE=(m,P,open,hem=0,long=null)=>{const{names}=P,{rinv}=KIN,hd=n=>{const j=names.indexOf(n);if(j<0)return[0,0,0];const w=rinv(Array.from(P.ibm.slice(j*16,j*16+16)));return[w[12],w[13],w[14]]},n=m.pos.length/3,o=new Float32Array(n*2),kind=names.map(x=>/^(head|jaw|ear)/.test(x)?1:/^tail/.test(x)?2:/^(upper_arm|forearm|hand)/.test(x)?3:/^(spine|chest|shoulder|neck)/.test(x)?4:/^hips/.test(x)?5:0),hp=hd('hips'),
  arm=['L','R'].map(s=>{const e=hd('forearm.'+s),h=hd('hand.'+s),d=[h[0]-e[0],h[1]-e[1],h[2]-e[2]],l=d[0]*d[0]+d[1]*d[1]+d[2]*d[2]||1;return{e,d:d.map(v=>v/l)}});
  for(let i=0;i<n;i++){const w=[0,0,0,0,0,0],x=m.pos[i*3],y=m.pos[i*3+1],z=m.pos[i*3+2];for(let j=0;j<4;j++)w[kind[m.jt[i*4+j]]]+=m.wt[i*4+j];
   const tail=Math.min(1,w[2]+(w[5]+w[0])*sst(hp[2]-.11,hp[2]-.15,z)*sst(hp[1]+.1,hp[1]+.04,y)*.85),A=arm[x*(arm[0].e[0]||1)>0?0:1],t=(x-A.e[0])*A.d[0]+(y-A.e[1])*A.d[1]+(z-A.e[2])*A.d[2];
   o[i*2]=Math.min(1,w[1]+tail+(w[3]+w[0]+(w[4]+w[5])*sst(hp[2]-.03,hp[2]-.07,z)*sst(hp[1]+.24,hp[1]+.18,y))*.5);o[i*2+1]=(w[3]*sst(.42,.28,t)+w[4]+w[5]*(long?1:sst(hp[1]+.07,hp[1]+.1,y)))*(1-tail)*(z>hp[2]&&w[3]<.5?sst(open-.012,open+.012,Math.abs(x-hp[0])-(long?(long[0]-open)*sst(long[1]+.012,long[1]-.012,y):0)):1)*(hem&&w[3]<.5?sst(-.004,.004,y-(long&&z<=hp[2]?long[2]:hem)):1)}return o};
 // replace one forearm and hand with a mirror image of the other, laid along the arm it replaces
 const MIRROR=(m,P,{from,top,cut})=>{const{rinv,sub,nz,cr,basis,add,dot,mm,ap}=KIN,to=from==='R'?'L':'R',J=n=>P.names.indexOf(n),hd=n=>{const w=rinv(Array.from(P.ibm.slice(J(n)*16,J(n)*16+16)));return[w[12],w[13],w[14]]},
  // the same hand frame fit() uses, so the copy sits on the instrument exactly as the good hand does
  fr=s=>{const e=hd('forearm.'+s),h=hd('hand.'+s),q=s==='L'?1:-1,y=nz(sub(h,e)),hz=[q,0,0],ax=cr(hz,y),sa=Math.hypot(...ax),ca=dot(hz,y),v=[0,-1,0],k=ax.map(x=>x/(sa||1)),kv=cr(k,v),kd=dot(k,v),z0=v.map((x,i)=>x*ca+kv[i]*sa+k[i]*kd*(1-ca)),z=nz(add(z0,y,-dot(z0,y)));return basis(h,cr(y,z),y,z)},A=rinv(fr(from)),B=fr(to),n=m.pos.length/3,
  arm=s=>{const S=new Set(['upper_arm.','forearm.','hand.'].map(x=>J(x+s)));return i=>{let w=0;for(let k=0;k<4;k++)if(S.has(m.jt[i*4+k]))w+=m.wt[i*4+k];return w>.5}},good=arm(from),bad=arm(to),swap=P.names.map((x,i)=>{const e=x.endsWith('.L')?x.slice(0,-1)+'R':x.endsWith('.R')?x.slice(0,-1)+'L':x;return Math.max(0,J(e))}),ix=[],nw=new Map(),o={pos:[],nrm:[],uv:[],jt:[],wt:[]},
  add_=i=>{let j=nw.get(i);if(j!==undefined)return j;j=n+nw.size;nw.set(i,j);const p=ap(A,[m.pos[i*3],m.pos[i*3+1],m.pos[i*3+2]]),q=ap(B,[-p[0],p[1],p[2]]),d=[m.nrm[i*3],m.nrm[i*3+1],m.nrm[i*3+2]],dr=M=>v=>[M[0]*v[0]+M[4]*v[1]+M[8]*v[2],M[1]*v[0]+M[5]*v[1]+M[9]*v[2],M[2]*v[0]+M[6]*v[1]+M[10]*v[2]],a=dr(A)(d);o.pos.push(...q);o.nrm.push(...dr(B)([-a[0],a[1],a[2]]));o.uv.push(m.uv[i*2],m.uv[i*2+1]);for(let k=0;k<4;k++){o.jt.push(swap[m.jt[i*4+k]]);o.wt.push(m.wt[i*4+k])}return j},T=m.idx;
  for(let t=0;t<T.length;t+=3){const a=T[t],b=T[t+1],c=T[t+2],hi=Math.max(m.pos[a*3+1],m.pos[b*3+1],m.pos[c*3+1]);if(!(hi<cut&&bad(a)&&bad(b)&&bad(c)))ix.push(a,b,c);if(hi<top&&good(a)&&good(b)&&good(c))ix.push(add_(a),add_(c),add_(b))}
  for(const k in o){const f=new Float32Array(m[k].length+o[k].length);f.set(m[k]);f.set(o[k],m[k].length);m[k]=f}m.idx=Uint32Array.from(ix)};
 const LAYER={jacket:(m,names)=>{const ua=new Set(['upper_arm.L','upper_arm.R'].map(n=>names.indexOf(n))),n=m.pos.length/3,o=new Float32Array(n);
  for(let i=0;i<n;i++){let w=0;for(let k=0;k<4;k++)if(ua.has(m.jt[i*4+k]))w+=m.wt[i*4+k];o[i]=sst(.45,.9,w)}return o}};
 // elbows: Tripo binds the sleeve with a narrow upper-arm/forearm seam, so a hard bend (singing) folds the sleeve into itself and
 // the two sides cut through each other in a ragged line. Spread the seam over ~5 cm each side of the elbow, measured along the
 // arm, so the sleeve rolls round the bend like a real one.
 const ELBOW=(m,P)=>{const names=P.names,{rinv}=KIN,hd=n=>{const j=names.indexOf(n);if(j<0)return null;const w=rinv(Array.from(P.ibm.slice(j*16,j*16+16)));return[w[12],w[13],w[14]]},n=m.pos.length/3,
  ss=(a,b,x)=>{const t=Math.min(1,Math.max(0,(x-a)/(b-a)));return t*t*(3-2*t)},nz=v=>{const l=Math.hypot(...v)||1;return v.map(x=>x/l)};
  for(const s of['L','R']){const U=names.indexOf('upper_arm.'+s),F=names.indexOf('forearm.'+s),u=hd('upper_arm.'+s),e=hd('forearm.'+s),h=hd('hand.'+s);if(U<0||F<0||!h)continue;
   const a=nz([e[0]-u[0],e[1]-u[1],e[2]-u[2]]),b=nz([h[0]-e[0],h[1]-e[1],h[2]-e[2]]),Wd=Math.hypot(e[0]-u[0],e[1]-u[1],e[2]-u[2])*.35;
   for(let i=0;i<n;i++){let w_=0,v=0;const W=new Map();for(let k=0;k<4;k++){const j=m.jt[i*4+k],w=m.wt[i*4+k];if(j===U)w_+=w;else if(j===F)v+=w;else if(w>0)W.set(j,(W.get(j)||0)+w)}const t=w_+v;if(t<.5)continue;
    const d=[m.pos[i*3]-e[0],m.pos[i*3+1]-e[1],m.pos[i*3+2]-e[2]],x=(d[0]*(a[0]+b[0])+d[1]*(a[1]+b[1])+d[2]*(a[2]+b[2]))*.5,ax=Math.abs(x);if(ax>Wd*1.6)continue;
    // only re-blend near the elbow: past the band keep the file's own weights
    const f=ss(-Wd,Wd,x),k_=ss(Wd*1.6,Wd,ax),fv=(t>1e-4?v/t:0)*(1-k_)+f*k_;W.set(U,t*(1-fv));W.set(F,t*fv);
    const top=[...W.entries()].sort((p,q)=>q[1]-p[1]).slice(0,4),sm=top.reduce((p,q)=>p+q[1],0)||1;for(let k=0;k<4;k++){m.jt[i*4+k]=top[k]?top[k][0]:0;m.wt[i*4+k]=top[k]?top[k][1]/sm:0}}}};
 // shoulders: the jacket's shoulder cap is split between chest/shoulder and upper arm along a hard line, so when the arm swings forward
 // (guitar, bass, mic) the cap folds into a lump on top and a dent in front. Blend chest+shoulder into upper arm over ~6 cm each side
 // of the arm root, measured along the arm, so the cap rolls over like a real sleeve head.
 const SHOULDER=(m,P)=>{const names=P.names,{rinv}=KIN,hd=n=>{const j=names.indexOf(n);if(j<0)return null;const w=rinv(Array.from(P.ibm.slice(j*16,j*16+16)));return[w[12],w[13],w[14]]},n=m.pos.length/3,
  ss=(a,b,x)=>{const t=Math.min(1,Math.max(0,(x-a)/(b-a)));return t*t*(3-2*t)},SW=typeof location!=='undefined'&&/shw=([\d.]+)/.test(location.search)?+RegExp.$1:.06,SC=typeof location!=='undefined'&&/shc=(-?[\d.]+)/.test(location.search)?+RegExp.$1:.01;
  for(const s of['L','R']){const U=names.indexOf('upper_arm.'+s),Sh=names.indexOf('shoulder.'+s),Ch=names.indexOf('chest'),u=hd('upper_arm.'+s),e=hd('forearm.'+s);if(U<0||Sh<0||Ch<0||!e)continue;
   const L=Math.hypot(e[0]-u[0],e[1]-u[1],e[2]-u[2]),a=[(e[0]-u[0])/L,(e[1]-u[1])/L,(e[2]-u[2])/L];
   for(let i=0;i<n;i++){const d=[m.pos[i*3]-u[0],m.pos[i*3+1]-u[1],m.pos[i*3+2]-u[2]],x=d[0]*a[0]+d[1]*a[1]+d[2]*a[2];if(x<-SW*1.8||x>SW*1.8)continue;const r=Math.hypot(d[0]-a[0]*x,d[1]-a[1]*x,d[2]-a[2]*x);if(r>.13)continue;
    let up=0,tr=0;const W=new Map();for(let k=0;k<4;k++){const j=m.jt[i*4+k],w=m.wt[i*4+k];if(j===U)up+=w;else if(j===Sh||j===Ch)tr+=w;else if(w>0)W.set(j,(W.get(j)||0)+w)}const t=up+tr;if(t<.6)continue;
    // only on this side's arm: the shoulder band, fading out away from the arm axis
    const k_=ss(.13,.09,r)*ss(SW*1.8,SW*1.2,Math.abs(x)),fu=(up/t)*(1-k_)+ss(SC-SW,SC+SW,x)*k_,ft=1-fu;
    let sh=0,ch=0;for(let k=0;k<4;k++){const j=m.jt[i*4+k],w=m.wt[i*4+k];if(j===Sh)sh+=w;else if(j===Ch)ch+=w}const st=sh+ch||1;
    W.set(U,t*fu);W.set(Sh,t*ft*(sh+ch>1e-4?sh/st:1));W.set(Ch,t*ft*(sh+ch>1e-4?ch/st:0));
    const top=[...W.entries()].sort((p,q)=>q[1]-p[1]).slice(0,4),sm=top.reduce((p,q)=>p+q[1],0)||1;for(let k=0;k<4;k++){m.jt[i*4+k]=top[k]?top[k][0]:0;m.wt[i*4+k]=top[k]?top[k][1]/sm:0}}}};
 // pants: Tripo weights the waistband and seat more than half to the thighs, so a wide stance drags the belt out of shape and
 // tears the centre-back seam open into flaps above the tail. The belt band rides the hips alone, thigh pull fades in below it,
 // and the left/right split across the seat is a smooth blend instead of a jagged line.
 const SEAT=(m,P)=>{const names=P.names,H=names.indexOf('hips'),L=names.indexOf('thigh.L'),R=names.indexOf('thigh.R');if(H<0||L<0||R<0)return;const{rinv}=KIN,hy=rinv(Array.from(P.ibm.slice(H*16,H*16+16)))[13],n=m.pos.length/3,
  ss=(a,b,x)=>{const t=Math.min(1,Math.max(0,(x-a)/(b-a)));return t*t*(3-2*t)};
  for(let i=0;i<n;i++){const x=m.pos[i*3],y=m.pos[i*3+1],z=m.pos[i*3+2];let l=0,r=0;const W=new Map();for(let k=0;k<4;k++){const j=m.jt[i*4+k],w=m.wt[i*4+k];if(j===L)l+=w;else if(j===R)r+=w;else if(w>0)W.set(j,(W.get(j)||0)+w)}const t=l+r;if(t<1e-4)continue;
   const keep=ss(hy+.04,hy-.06,y),seat=ss(hy-.24,hy-.16,y)*ss(.07,.02,z)*ss(.12,.05,Math.abs(x)),fl=t>1e-4?l/t:.5,f=fl*(1-seat)+ss(-.1,.1,x)*seat,tt=t*keep;
   W.set(H,(W.get(H)||0)+t-tt);W.set(L,tt*f);W.set(R,tt*(1-f));
   const top=[...W.entries()].sort((p,q)=>q[1]-p[1]).slice(0,4),sm=top.reduce((p,q)=>p+q[1],0)||1;for(let k=0;k<4;k++){m.jt[i*4+k]=top[k]?top[k][0]:0;m.wt[i*4+k]=top[k]?top[k][1]/sm:0}}};
 let tucked=0,culled=0;const SEG={hips:'spine',spine:'chest',chest:'neck',neck:'head','shoulder.L':'upper_arm.L','upper_arm.L':'forearm.L','forearm.L':'hand.L','shoulder.R':'upper_arm.R','upper_arm.R':'forearm.R','forearm.R':'hand.R','thigh.L':'shin.L','shin.L':'foot.L','thigh.R':'shin.R','shin.R':'foot.R'};
 const tuck=(m,P,O)=>{const names=P.names,om=Object.values(O.meshes),R=.05,C=R,key=(x,y,z)=>`${Math.floor(x/C)},${Math.floor(y/C)},${Math.floor(z/C)}`,G=new Map(),jmap=O.names.map(n=>names.indexOf(n)),{rinv}=KIN,
  head=names.map((_,j)=>{const w=rinv(Array.from(P.ibm.slice(j*16,j*16+16)));return[w[12],w[13],w[14]]}),
  // each joint's bone as a segment (joint to child joint), used as the "inside" of the garment
  seg=names.map((n,j)=>{const c=names.indexOf(SEG[n]);return[head[j],c>=0?head[c]:head[j]]}),
  axis=(j,x,y,z)=>{const[a,b]=seg[j],d=[b[0]-a[0],b[1]-a[1],b[2]-a[2]],L=d[0]*d[0]+d[1]*d[1]+d[2]*d[2],t=L>1e-9?Math.min(1,Math.max(0,((x-a[0])*d[0]+(y-a[1])*d[1]+(z-a[2])*d[2])/L)):0;return[a[0]+d[0]*t,a[1]+d[1]*t,a[2]+d[2]*t]};
  om.forEach((q,qi)=>{for(let i=0;i<q.pos.length/3;i++){const k=key(q.pos[i*3],q.pos[i*3+1],q.pos[i*3+2]);let a=G.get(k);if(!a)G.set(k,a=[]);a.push(qi,i)}});
  // triangles of the outer garment in a grid, for the cover test below
  const TG=new Map(),TC=.03,tk=(a,b,c)=>a+','+b+','+c;let nt=0;const TR=[];om.forEach(q=>{for(let t=0;t<q.idx.length;t+=3){const v=[q.idx[t],q.idx[t+1],q.idx[t+2]].map(i=>[q.pos[i*3],q.pos[i*3+1],q.pos[i*3+2]]);TR.push(v);const lo=[0,1,2].map(a=>Math.floor(Math.min(v[0][a],v[1][a],v[2][a])/TC)),hi=[0,1,2].map(a=>Math.floor(Math.max(v[0][a],v[1][a],v[2][a])/TC));
   for(let a=lo[0];a<=hi[0];a++)for(let b=lo[1];b<=hi[1];b++)for(let c=lo[2];c<=hi[2];c++){const k=tk(a,b,c);let L=TG.get(k);if(!L)TG.set(k,L=[]);L.push(nt)}nt++}});
  const stamp=new Int32Array(nt).fill(-1),
  // does a ray from p going out (direction d, up to len) hit the outer garment?
  hit=(p,d,len,id)=>{for(let s=0;s<=len;s+=TC*.5){const k=tk(Math.floor((p[0]+d[0]*s)/TC),Math.floor((p[1]+d[1]*s)/TC),Math.floor((p[2]+d[2]*s)/TC)),L=TG.get(k);if(!L)continue;for(const t of L){if(stamp[t]===id)continue;stamp[t]=id;const[a,b,c]=TR[t],e1=[b[0]-a[0],b[1]-a[1],b[2]-a[2]],e2=[c[0]-a[0],c[1]-a[1],c[2]-a[2]],h=[d[1]*e2[2]-d[2]*e2[1],d[2]*e2[0]-d[0]*e2[2],d[0]*e2[1]-d[1]*e2[0]],det=e1[0]*h[0]+e1[1]*h[1]+e1[2]*h[2];if(Math.abs(det)<1e-12)continue;const iv=1/det,sv=[p[0]-a[0],p[1]-a[1],p[2]-a[2]],u=(sv[0]*h[0]+sv[1]*h[1]+sv[2]*h[2])*iv;if(u<0||u>1)continue;const qv=[sv[1]*e1[2]-sv[2]*e1[1],sv[2]*e1[0]-sv[0]*e1[2],sv[0]*e1[1]-sv[1]*e1[0]],v=(d[0]*qv[0]+d[1]*qv[1]+d[2]*qv[2])*iv;if(v<0||u+v>1)continue;const tt=(e2[0]*qv[0]+e2[1]*qv[1]+e2[2]*qv[2])*iv;if(tt>-.004&&tt<len)return true}}return false};
  const n=m.pos.length/3,W=new Float32Array(names.length),MG=.007,cov=new Uint8Array(n);
  // shirt sleeves and shoulder caps always sit inside the jacket's sleeves; at rest the armpit gap lets rays out, so count them by their arm weight
  const AJ=new Set(names.map((n,j)=>/^(shoulder|upper_arm|forearm)\./.test(n)?j:-1)),arm=i=>{let w=0;for(let k=0;k<4;k++)if(AJ.has(m.jt[i*4+k]))w+=m.wt[i*4+k];return w};
  for(let i=0;i<n;i++){const x=m.pos[i*3],y=m.pos[i*3+1],z=m.pos[i*3+2],cx=Math.floor(x/C),cy=Math.floor(y/C),cz=Math.floor(z/C);let bd=R*R,bq=null,bi=-1;
   // covered: along the line from its bone out through it (to 8 cm past it) there is outer garment, even where the shirt pokes past it at rest; also checked along four slanted lines, so the shirt just inside a lapel edge stays
   {let jd=0;for(let k=1;k<4;k++)if(m.wt[i*4+k]>m.wt[i*4+jd])jd=k;const a0=axis(m.jt[i*4+jd],x,y,z),o=[x-a0[0],y-a0[1],z-a0[2]],ol=Math.hypot(...o);if(ol>1e-5){const d0=o.map(v=>v/ol),t1=Math.abs(d0[1])<.9?[0,1,0]:[1,0,0],u=[d0[1]*t1[2]-d0[2]*t1[1],d0[2]*t1[0]-d0[0]*t1[2],d0[0]*t1[1]-d0[1]*t1[0]],ul=Math.hypot(...u),w=[d0[1]*u[2]-d0[2]*u[1],d0[2]*u[0]-d0[0]*u[2],d0[0]*u[1]-d0[1]*u[0]];let hits=0,ctr=0;
    for(const[e,g]of[[0,0],[.5,0],[-.5,0],[0,.5],[0,-.5]]){const d=d0.map((v,a)=>v+(u[a]/ul)*e+(w[a]/ul)*g),dl=Math.hypot(...d),h=hit(a0,d.map(v=>v/dl),ol+.08,i*5+(e>0?1:e<0?2:g>0?3:g<0?4:0));hits+=h;if(!e&&!g)ctr=h}cov[i]=hits>=4||ctr&&hits>=3||arm(i)>.3}}
   for(let a=-1;a<=1;a++)for(let b=-1;b<=1;b++)for(let c=-1;c<=1;c++){const L=G.get(`${cx+a},${cy+b},${cz+c}`);if(!L)continue;for(let t=0;t<L.length;t+=2){const q=om[L[t]],j=L[t+1],dx=q.pos[j*3]-x,dy=q.pos[j*3+1]-y,dz=q.pos[j*3+2]-z,d=dx*dx+dy*dy+dz*dz;if(d<bd){bd=d;bq=q;bi=j}}}
   if(!bq)continue;const d=Math.sqrt(bd);
   // near the outer garment (within 5 cm, full strength inside 2.5 cm): follow its skinning, so both fold the same way in every pose
   const f=sst(R,R*.5,d);if(f<=0)continue;tucked++;
   W.fill(0);for(let k=0;k<4;k++)W[m.jt[i*4+k]]+=m.wt[i*4+k]*(1-f);for(let k=0;k<4;k++){const j=jmap[bq.jt[bi*4+k]];if(j>=0)W[j]+=bq.wt[bi*4+k]*f}
   const top=[...W.keys()].sort((a,b)=>W[b]-W[a]).slice(0,4),s=top.reduce((a,j)=>a+W[j],0)||1;top.forEach((j,k)=>{m.jt[i*4+k]=j;m.wt[i*4+k]=W[j]/s});
   // and sit inside it: measured out from the bone it hangs on, stay at least MG closer than the outer garment
   const ax=axis(top[0],x,y,z),rs=Math.hypot(x-ax[0],y-ax[1],z-ax[2]),jx=bq.pos[bi*3],jy=bq.pos[bi*3+1],jz=bq.pos[bi*3+2],aj=axis(top[0],jx,jy,jz),rj=Math.hypot(jx-aj[0],jy-aj[1],jz-aj[2]),lim=Math.max(rj-MG,rj*.6);
   if(rs>lim&&rs>1e-5){const k=1-(1-lim/rs)*f;m.pos[i*3]=ax[0]+(x-ax[0])*k;m.pos[i*3+1]=ax[1]+(y-ax[1])*k;m.pos[i*3+2]=ax[2]+(z-ax[2])*k}}
  // what the outer garment hides completely is not drawn at all, so it can't poke through in any pose
  const keep=[];for(let t=0;t<m.idx.length;t+=3)if(!(cov[m.idx[t]]&&cov[m.idx[t+1]]&&cov[m.idx[t+2]]))keep.push(m.idx[t],m.idx[t+1],m.idx[t+2]);culled+=(m.idx.length-keep.length)/3;m.idx=Uint32Array.from(keep)};
 // load one file of a model set (embedded as base64 in GLB_DATA) once; resolves to {names, rest positions, pieces:[{name, vao, n, tex}]}
 const gc={},get=(set,file)=>gc[set+file]??=(async()=>{const e=typeof GLB_DATA!=='undefined'&&GLB_DATA[set]?.[file];if(e)return b64(e);const r=await fetch(typeof GLB_URLS!=='undefined'&&GLB_URLS[set]?.[file]||`models/${set}/${file}.glb`);if(!r.ok)throw Error(file+' '+r.status);return r.arrayBuffer()})().catch(e=>{delete gc[set+file];throw e});
 // can this copy of the game reach the model files? (a downloaded single HTML can't, and keeps the classic characters)
 // only the reply's headers are read; the 25 MB file itself is fetched when someone wears it
 const reach=async set=>{const c=new AbortController();try{const r=await fetch(typeof GLB_URLS!=='undefined'&&GLB_URLS[set]?.body||`models/${set}/body.glb`,{signal:c.signal});return r.ok}catch(e){return false}finally{c.abort()}};
 const ok={},probe=set=>ok[set]??=(typeof GLB_FILES==='undefined'||!GLB_FILES[set]?Promise.resolve(false):typeof GLB_DATA!=='undefined'&&GLB_DATA[set]?Promise.resolve(true):reach(set)).then(v=>(ok[set+'!']=v,v));
 const raw={},geo=(set,file)=>raw[set+file]??=get(set,file).then(parse),piece=(set,file,gloss,under)=>cache[set+file+(under?'~'+under:'')]??=(async()=>{const OV=under?await geo(set,under):null,P=under?parse(await get(set,file)):await geo(set,file);if(!OV){delete gc[set+file];delete raw[set+file]}const maps=P=>Promise.all(P.mats.map(async m=>{const[tex,nrm,orm]=await Promise.all([m.img,m.nrm,m.orm].map(b=>b?texture(b):null));return{tex,nrm,orm,ao:m.ao}})),T=await maps(P),hp=P.names.indexOf('hips'),tl=new Set(P.names.map((n,i)=>/^tail/.test(n)?i:-1));
  // clothing never follows the tail: auto-weighting often binds the back hem to tail.0, which lifts it off the belt
  if(file!=='body'&&hp>=0)for(const m of Object.values(P.meshes))for(let i=0;i<m.jt.length;i++)if(tl.has(m.jt[i]))m.jt[i]=hp;
  if(file==='pants')for(const m of Object.values(P.meshes))SEAT(m,P);
  if(file==='jacket')for(const m of Object.values(P.meshes)){ELBOW(m,P);if(!(typeof location!=='undefined'&&/shw=0/.test(location.search)))SHOULDER(m,P)}
  if(OV)for(const m of Object.values(P.meshes))tuck(m,P,OV);
  // torso surface points (model rest), so straps and other worn-over gear can be laid on top of the real clothes
  const TJ=new Set(P.names.map((n,i)=>/^(hips|spine|chest|neck|shoulder\.)/.test(n)?i:-1)),tor=[];for(const m of Object.values(P.meshes))for(let i=0;i<m.pos.length/3;i+=2){let w=0;for(let k=0;k<4;k++)if(TJ.has(m.jt[i*4+k]))w+=m.wt[i*4+k];if(w>.6)tor.push(m.pos[i*3],m.pos[i*3+1],m.pos[i*3+2])}
  const{rinv}=KIN,rest=P.names.map((_,j)=>{const w=rinv(Array.from(P.ibm.slice(j*16,j*16+16)));return[w[12],w[13],w[14]]}),of=file==='body'&&OUTFIT[set],pieces=[];
  const add=async(P,T,set,G)=>{for(const[name,m]of Object.entries(P.meshes)){if(G?.mirror&&!/groom=off/.test(location.search))MIRROR(m,P,G.mirror);let zone=file==='body'?ZONE(m,P,OPEN[set]||0,HEM[set],LONG[set]):null,gr=null;
   // clothes keep their own colours: only the coat showing at the neck takes a fur dye
   if(zone&&m.kind)for(let i=0,vv=m.kind.includes(10)||m.kind.includes(12)||m.kind.includes(14);i<m.kind.length;i++){/* a velvet, denim or striped jacket is marked outright, and is the only thing the jacket colours touch */zone[i*2]=m.kind[i]===1||m.kind[i]===6||m.kind[i]===-1?1:0;zone[i*2+1]=OUTFIT[set]?0:m.seam&&m.seam[i]<.03?SEAM(m.seam[i]):vv?+(m.kind[i]>=10):m.kind[i]===3||m.kind[i]===7?zone[i*2+1]:0}
   if(G&&P.mats[m.mat].img&&!/groom=off/.test(location.search)){try{gr=await groomed(P.mats[m.mat].img,{pos:m.pos,nrm:m.nrm,uv:m.uv,jt:m.jt,wt:m.wt,idx:m.idx,kind:m.kind,seam:m.seam,strands:!!P.hair,names:P.names,rest,zone,c:G,...GOPT()});for(const k of['pos','nrm','uv','jt','wt','idx'])m[k]=gr[k];zone=gr.zone}catch(e){console.error('groom',e)}}
   const lk=gr&&P.hair&&m.kind&&m.kind.includes(9)?{...P.hair,j:P.names.indexOf('head')}:null;pieces.push({name,...upload(m,gloss,/^underarm/.test(name)?null:LAYER[file]?.(m,P.names),zone,gr),hb:gr?.hair,lk,lh:lk&&locksVao(lk.buf),...T[m.mat],g:gr?G:null,pri:1,lea:LEATHER.has(file)})}};
  await add(P,T,set,file==='body'&&GROOMS[of?of.of:set]);
  if(of){const B=await geo(of.of,file);delete gc[of.of+file];delete raw[of.of+file];await add(B,await maps(B),of.of,{...GROOMS[of.of],keep:of})}
return{names:P.names,par:P.par,rest,pieces,tor:Float32Array.from(tor)}})().catch(e=>{delete cache[set+file+(under?'~'+under:'')];throw e});
 // a set whose file turned out broken or unreachable: the animal goes back to its built character
 const fail=set=>{ok[set+'!']=false};
 // give back the graphics memory of every set not in keep
 const free=keep=>{for(const k in cache){if([...keep].some(s=>k.startsWith(s)))continue;const p=cache[k];delete cache[k];p.then(o=>{for(const q of o.pieces){gl.deleteVertexArray(q.vao);gl.deleteBuffer(q.vb);gl.deleteBuffer(q.ib);if(q.kb)gl.deleteBuffer(q.kb);if(q.h){gl.deleteVertexArray(q.h.vao);gl.deleteBuffer(q.h.vb)}if(q.lh){gl.deleteVertexArray(q.lh.vao);gl.deleteBuffer(q.lh.vb)}for(const t of[q.tex,q.nrm,q.orm])if(t)drop(t)}},()=>{})}};
 /* retarget: build the constant per-joint matrices for a skeleton */
 const fit=(names,rest,o={})=>{const K=KIN,{mm,tr,sc,orth,rinv,sub,len,nz,cr,basis,ap}=K,B=K.bind,ix=n=>names.indexOf(n),P=n=>rest[ix(n)],
  // torso, neck, head, shoulders, jaw and ears: one shared map from the model's rest into game bind space
  hp=P('hips'),sa=P('upper_arm.L'),sx=o.s||1,ty=(B.PV[1]+B.SH[1]-sx*(hp[1]+sa[1]))/2,T=mm(tr(0,ty,0),sc(sx),tr(-hp[0],0,-(o.z??hp[2]))),
  bone=(Gb,Fr,ky)=>mm(Gb,sc(sx,ky,sx),rinv(Fr)),A=[],src=[],L=n=>n.endsWith('.L'),out={T,A,src,names};
  const map=(n,g,a)=>{const j=ix(n);if(j<0)return;src[j]=g;A[j]=a};
  for(const n of['hips'])map(n,0,T);map('spine',[0,1],T);map('chest',1,T);for(const s of['L','R'])map('shoulder.'+s,1,T);map('neck',2,T);map('head',3,T);map('jaw','jaw',T);map('ear.L',17,T);map('ear.R',18,T);
  for(const s of['L','R']){const q=s==='L'?1:-1,f=v=>[v[0]*q,v[1],v[2]],gS=f(B.SH),gE=f(B.EL),gW=f(B.WR),gn=cr([0,0,-1],sub(gW,gS)),u=P('upper_arm.'+s),e=P('forearm.'+s),h=P('hand.'+s),fn=cr([0,0,-1],sub(h,u)),o_=q>0?4:7;
   map('upper_arm.'+s,o_,bone(orth(gS,sub(gE,gS),gn),orth(u,sub(e,u),fn),len(sub(gE,gS))/len(sub(e,u))));
   map('forearm.'+s,o_+1,bone(orth(gE,sub(gW,gE),gn),orth(e,sub(h,e),fn),len(sub(gW,gE))/len(sub(h,e))));
   // hand space: wrist at 0, fingers +y, palm +z; palms are assumed down in a T-pose, and turned with the arm for an A-pose rest
   const y=nz(sub(h,e)),hz=[q,0,0],ax=cr(hz,y),sa=len(ax),ca=K.dot(hz,y),rot=v=>{if(sa<1e-6)return v;const k=ax.map(x=>x/sa),kv=cr(k,v),kd=K.dot(k,v);return v.map((x,i)=>x*ca+kv[i]*sa+k[i]*kd*(1-ca))},z0=o.palm||rot([0,-1,0]),z=nz(K.add(z0,y,-K.dot(z0,y))),x=cr(y,z);map('hand.'+s,o_+2,mm(sc(o.hand||sx),rinv(basis(h,x,y,z))));
   const gH=f(B.HP),gK=f(B.KN),gA=f(B.AN),gm=cr([0,0,1],sub(gA,gH)),t=P('thigh.'+s),k=P('shin.'+s),a=P('foot.'+s),fm=cr([0,0,1],sub(a,t)),b_=q>0?10:13;
   map('thigh.'+s,b_,bone(orth(gH,sub(gK,gH),gm),orth(t,sub(k,t),fm),len(sub(gK,gH))/len(sub(k,t))));
   map('shin.'+s,b_+1,bone(orth(gK,sub(gA,gK),gm),orth(k,sub(a,k),fm),len(sub(gA,gK))/len(sub(a,k))));
   map('foot.'+s,b_+2,mm(tr(...gA),sc(sx),tr(-a[0],-a[1],-a[2])))}
  // tail: game segments run along -z in tail space, each TL/3 long
  const TL=o.tl||.7,tj=[0,1,2,3].map(i=>P('tail.'+i));if(tj.every(Boolean))for(let i=0;i<4;i++){const a=tj[i],b=tj[Math.min(3,i+1)],dir=i<3?nz(sub(b,a)):nz(sub(a,tj[2])),z=dir.map(v=>-v),yy=nz(K.add([0,1,0],z,-z[1])),x=cr(yy,z),sl=i<3?len(sub(b,a)):len(sub(a,tj[2])),g=19+Math.min(i,2),off=-Math.min(i,3)*TL/3+(i===3?0:0);
   map('tail.'+i,g,mm(tr(0,0,i===3?-TL:off),sc(sx,sx,(TL/3)/sl),rinv(basis(a,x,yy,z))))}
  // shoulders: a shoulder bone that only followed the chest left the shoulder caps stretched; let it share part of the upper arm's turn away from the bind pose
  // (both sides map the model's rest the same way, so this works for any rest arm angle: T-pose, 40° or 70° A-pose)
  const shk=o.shk??(typeof location!=='undefined'&&/shk=([\d.]+)/.test(location.search)?+RegExp.$1:.25);for(const[s,o_]of[['L',4],['R',7]]){const j=ix('shoulder.'+s),u=ix('upper_arm.'+s);if(j>=0&&u>=0&&shk>0){src[j]={a:1,Aa:T,b:o_,Ab:o.sw?mm(tr(s==='L'?-o.sw:o.sw,0,0),T):T,k:shk};A[j]=null}}
  if(o.par)for(let j=0;j<names.length;j++)if(src[j]==null){let a=o.par[j];while(a>=0&&src[a]==null)a=o.par[a];if(a>=0){src[j]=src[a];A[j]=A[a]}else{src[j]=0;A[j]=T}}
  out.jaw=P('jaw')?ap(T,P('jaw')):[0,1.64,.02];out.ear=P('ear.L')?ap(T,P('ear.L')):[.1,1.78,0];out.lift=Math.max(0,sx*P('foot.L')[1]-B.AN[1]);return out};
 // skin matrices for one frame
 const mats=(F,M,mo)=>{const{mm,tr,rx}=KIN,J=F.jaw,o=[];for(let j=0;j<F.A.length;j++){const g=F.src[j];let m;if(g&&g.Aa){const p=mm(M[g.a],g.Aa),q=mm(M[g.b],g.Ab);o.push(p.map((v,i)=>v+(q[i]-v)*g.k));continue}if(g==null)m=M[3];else if(Array.isArray(g))m=M[g[0]].map((v,i)=>(v+M[g[1]][i])*.5);else if(g==='jaw')m=mm(M[3],tr(...J),rx(Math.max(0,Math.min(.3,(mo||0)*.6-.03))),tr(-J[0],-J[1],-J[2]));else m=M[g];o.push(F.A[j]?mm(m,F.A[j]):m)}return o};
 // the clothed torso as a field a strap can be pushed out of: pts in game bind space (after fit's torso map T)
 const hull=(F,L)=>{const{ap}=KIN,C=.03,G=new Map(),k=(x,y,z)=>x+','+y+','+z;let zs=0,n=0;for(const a of L)for(let i=0;i<a.length;i+=3){const p=ap(F.T,[a[i],a[i+1],a[i+2]]);if(p[1]<.95)continue;zs+=p[2];n++;const key=k(Math.floor(p[0]/C),Math.floor(p[1]/C),Math.floor(p[2]/C));let b=G.get(key);if(!b)G.set(key,b=[]);b.push(p)}
  const zc=n?zs/n:0;
  // push p (bind space) out along the line from the torso core through it until it clears every clothed point near that line by clr
  return(p,clr=.012,r=.028,pull=0)=>{const o=[0,Math.min(p[1],1.36),zc],d=[p[0]-o[0],p[1]-o[1],p[2]-o[2]],dl=Math.hypot(...d);if(dl<1e-4)return p;d[0]/=dl;d[1]/=dl;d[2]/=dl;let mx=-1;
   for(let t=0;t<=dl+.1;t+=C*.7){const q=[o[0]+d[0]*t,o[1]+d[1]*t,o[2]+d[2]*t],cx=Math.floor(q[0]/C),cy=Math.floor(q[1]/C),cz=Math.floor(q[2]/C);for(let a=-1;a<=1;a++)for(let b=-1;b<=1;b++)for(let c=-1;c<=1;c++){const B=G.get(k(cx+a,cy+b,cz+c));if(!B)continue;for(const v of B){const w=[v[0]-o[0],v[1]-o[1],v[2]-o[2]],s=w[0]*d[0]+w[1]*d[1]+w[2]*d[2];if(s<=mx)continue;const e=[w[0]-d[0]*s,w[1]-d[1]*s,w[2]-d[2]*s];if(e[0]*e[0]+e[1]*e[1]+e[2]*e[2]<r*r)mx=s}}}
   // pull: how far a point that hangs clear of the clothes is drawn in to lie on them
   let need=mx+clr;if(mx>0&&need<dl&&pull)need=dl+(need-dl)*pull;return need>dl||pull&&mx>0?[o[0]+d[0]*need,o[1]+d[1]*need,o[2]+d[2]*need]:p}};
 // every model set in the build (skins: <animal>_<skin>) is checked once at start, so dress() knows which ones this copy can reach
 if(typeof GLB_FILES!=='undefined')for(const s of Object.keys(GLB_FILES))probe(s);
 return{get tucked(){return[tucked,culled]},piece,fit,hull,mats,parse,probe,fail,free,get shared(){return[TX.size,[...TX.values()].reduce((a,e)=>a+e.n,0)]},get sets(){return Object.keys(cache).length},has:set=>!!ok[set+'!']&&(!OUTFIT[set]||!!ok[OUTFIT[set].of+'!']),base:set=>OUTFIT[set]?.of||set,broad:set=>BROAD[OUTFIT[set]?.of||set]||{}}})();

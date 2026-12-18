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
  for(const nd of J.nodes){if(nd.mesh==null)continue;const p=J.meshes[nd.mesh].primitives[0],A=p.attributes;meshes[nd.name]={pos:acc(A.POSITION),nrm:acc(A.NORMAL),uv:acc(A.TEXCOORD_0),jt:acc(A.JOINTS_0),wt:acc(A.WEIGHTS_0),idx:Uint32Array.from(acc(p.indices)),mat:p.material||0}}
  const blob=t=>{if(!t)return null;const im=J.images[J.textures[t.index].source],v=J.bufferViews[im.bufferView];return new Blob([new Uint8Array(buf,bo+(v.byteOffset||0),v.byteLength)],{type:im.mimeType})};
  // per material: base colour, normal map, and ORM (occlusion R, roughness G, metallic B, as Blender writes it into metallicRoughnessTexture)
  const mats=(J.materials||[{}]).map(mt=>{const pb=mt.pbrMetallicRoughness||{};return{img:blob(pb.baseColorTexture),nrm:blob(mt.normalTexture),orm:blob(pb.metallicRoughnessTexture||mt.occlusionTexture),ao:!!mt.occlusionTexture}});
  return{names,par,ibm,meshes,mats}};
 const b64=s=>{const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return u.buffer};
 // one interleaved buffer in the layout the skinned shader reads (see skinVao): p n c m i0(uv,0,1) joints weights
 const upload=(m,gloss)=>{const n=m.pos.length/3,D=new ArrayBuffer(n*72),F=new Float32Array(D),U=new Uint8Array(D);
  for(let i=0;i<n;i++){const f=i*18;F[f]=m.pos[i*3];F[f+1]=m.pos[i*3+1];F[f+2]=m.pos[i*3+2];F[f+3]=m.nrm[i*3];F[f+4]=m.nrm[i*3+1];F[f+5]=m.nrm[i*3+2];F[f+6]=F[f+7]=F[f+8]=1;F[f+9]=0;F[f+10]=gloss;F[f+11]=0;F[f+12]=m.uv[i*2];F[f+13]=m.uv[i*2+1];F[f+14]=0;F[f+15]=1;
   const w=[0,1,2,3].map(k=>m.wt[i*4+k]),s=w.reduce((a,b)=>a+b,0)||1,q=w.map(x=>Math.round(x/s*255));q[q.indexOf(Math.max(...q))]+=255-q.reduce((a,b)=>a+b,0);for(let k=0;k<4;k++){U[i*72+64+k]=m.jt[i*4+k];U[i*72+68+k]=q[k]}}
  const vb=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.bufferData(gl.ARRAY_BUFFER,D,gl.STATIC_DRAW);return{...skinVao(vb,m.idx),ready:1}};
 const texture=async blob=>{let bm=await createImageBitmap(blob);const mx=Math.min(gl.getParameter(gl.MAX_TEXTURE_SIZE),8192);if(bm.width>mx||bm.height>mx){const k=mx/Math.max(bm.width,bm.height);bm=await createImageBitmap(blob,{resizeWidth:Math.floor(bm.width*k),resizeHeight:Math.floor(bm.height*k),resizeQuality:'high'})}const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,bm);gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);const an=gl.getExtension('EXT_texture_filter_anisotropic');if(an)gl.texParameterf(gl.TEXTURE_2D,an.TEXTURE_MAX_ANISOTROPY_EXT,8);return t};
 const cache={};
 // load one file of a model set (embedded as base64 in GLB_DATA) once; resolves to {names, rest positions, pieces:[{name, vao, n, tex}]}
 const gc={},get=(set,file)=>gc[set+file]??=(async()=>{const e=typeof GLB_DATA!=='undefined'&&GLB_DATA[set]?.[file];if(e)return b64(e);const r=await fetch(typeof GLB_URLS!=='undefined'&&GLB_URLS[set]?.[file]||`models/${set}/${file}.glb`);if(!r.ok)throw Error(file+' '+r.status);return r.arrayBuffer()})();
 // can this copy of the game reach the model files? (a downloaded single HTML can't, and keeps the classic characters)
 const ok={},probe=set=>ok[set]??=(typeof GLB_FILES==='undefined'||!GLB_FILES[set]?Promise.resolve(false):get(set,'body').then(()=>true,()=>false)).then(v=>(ok[set+'!']=v,v));
 const piece=(set,file,gloss)=>cache[set+file]??=(async()=>{const P=parse(await get(set,file));if(file!=='body')delete gc[set+file];const T=await Promise.all(P.mats.map(async m=>{const[tex,nrm,orm]=await Promise.all([m.img,m.nrm,m.orm].map(b=>b?texture(b):null));return{tex,nrm,orm,ao:m.ao}})),hp=P.names.indexOf('hips'),tl=new Set(P.names.map((n,i)=>/^tail/.test(n)?i:-1));
  // clothing never follows the tail: auto-weighting often binds the back hem to tail.0, which lifts it off the belt
  if(file!=='body'&&hp>=0)for(const m of Object.values(P.meshes))for(let i=0;i<m.jt.length;i++)if(tl.has(m.jt[i]))m.jt[i]=hp;
  const pieces=Object.entries(P.meshes).map(([name,m])=>({name,...upload(m,gloss),...T[m.mat]}));
  const{rinv}=KIN,rest=P.names.map((_,j)=>{const w=rinv(Array.from(P.ibm.slice(j*16,j*16+16)));return[w[12],w[13],w[14]]});return{names:P.names,par:P.par,rest,pieces}})();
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
  // shoulders: the model is in T-pose and the game's arms hang lower, so a shoulder bone that only followed the chest left the shoulder caps stretched; let it share part of the upper arm's turn
  const shk=o.shk??(typeof location!=='undefined'&&/shk=([\d.]+)/.test(location.search)?+RegExp.$1:.25);for(const[s,o_]of[['L',4],['R',7]]){const j=ix('shoulder.'+s),u=ix('upper_arm.'+s);if(j>=0&&u>=0&&shk>0){src[j]={a:1,Aa:T,b:o_,Ab:A[u],k:shk};A[j]=null}}
  if(o.par)for(let j=0;j<names.length;j++)if(src[j]==null){let a=o.par[j];while(a>=0&&src[a]==null)a=o.par[a];if(a>=0){src[j]=src[a];A[j]=A[a]}else{src[j]=0;A[j]=T}}
  out.jaw=P('jaw')?ap(T,P('jaw')):[0,1.64,.02];out.ear=P('ear.L')?ap(T,P('ear.L')):[.1,1.78,0];out.lift=Math.max(0,sx*P('foot.L')[1]-B.AN[1]);return out};
 // skin matrices for one frame
 const mats=(F,M,mo)=>{const{mm,tr,rx}=KIN,J=F.jaw,o=[];for(let j=0;j<F.A.length;j++){const g=F.src[j];let m;if(g&&g.Aa){const p=mm(M[g.a],g.Aa),q=mm(M[g.b],g.Ab);o.push(p.map((v,i)=>v+(q[i]-v)*g.k));continue}if(g==null)m=M[3];else if(Array.isArray(g))m=M[g[0]].map((v,i)=>(v+M[g[1]][i])*.5);else if(g==='jaw')m=mm(M[3],tr(...J),rx(Math.max(0,Math.min(.3,(mo||0)*.6-.03))),tr(-J[0],-J[1],-J[2]));else m=M[g];o.push(F.A[j]?mm(m,F.A[j]):m)}return o};
 probe('fox');
 return{piece,fit,mats,parse,probe,has:set=>!!ok[set+'!']}})();

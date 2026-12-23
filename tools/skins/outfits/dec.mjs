import {NodeIO} from '@gltf-transform/core';import {ALL_EXTENSIONS} from '@gltf-transform/extensions';import {dequantize} from '@gltf-transform/functions';import {MeshoptDecoder} from 'meshoptimizer';
await MeshoptDecoder.ready;const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder});
const d=await io.read(process.argv[2]);const r=d.getRoot();for(const e of r.listExtensionsUsed()){console.log(e.extensionName);if(/meshopt/.test(e.extensionName))e.dispose()}
for(const m of r.listMeshes())for(const p of m.listPrimitives())console.log(m.getName(),p.getIndices().getCount()/3,p.listSemantics(),p.listAttributes().map(a=>a.getComponentType()+':'+a.getNormalized()));
for(const t of r.listTextures())console.log(t.getName(),t.getMimeType(),t.getSize());await io.write(process.argv[3],d);

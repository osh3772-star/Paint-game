// Weld identical positions before reduction. The colour atlas is sampled from the original UVs afterwards.
import fs from 'node:fs';
import {MeshoptSimplifier as m} from '../QA/SurfaceLib/node_modules/meshoptimizer/index.js';
await m.ready;
const [file,output,count]=process.argv.slice(2);
const data=fs.readFileSync(file);
if(data.readUInt32LE(8)!==data.length) throw Error('Incomplete transfer');
const end=20+data.readUInt32LE(12);
const g=JSON.parse(data.toString('utf8',20,end));
const p=g.meshes[0].primitives[0];
function attr(i,components) {
 const a=g.accessors[i],b=g.bufferViews[a.bufferView];
 const T=({5123:Uint16Array,5125:Uint32Array,5126:Float32Array})[a.componentType];
 if(b.byteStride&&b.byteStride!==components*T.BYTES_PER_ELEMENT) throw Error('Interleaved GLB');
 return new T(data.buffer,data.byteOffset+end+8+(b.byteOffset||0)+(a.byteOffset||0),a.count*components);
}
const position=attr(p.attributes.POSITION,3);
const remap=m.generatePositionRemap(position,3);
const original=Uint32Array.from(attr(p.indices,1),id=>remap[id]);
const [reduced,error]=m.simplify(original,position,3,Number(count)*3,1,['Prune','Permissive']);
console.log(file,original.length/3,reduced.length/3,error);
fs.writeFileSync(output,reduced);


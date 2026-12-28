// Compress Blender exports (blender/_export/*.glb) into public/assets with meshopt + quantization.
import fs from 'node:fs'; import path from 'node:path'
import { NodeIO, Logger, Verbosity } from '@gltf-transform/core'
import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions'
import { dedup, prune, weld, meshopt, reorder, quantize } from '@gltf-transform/functions'
import { MeshoptEncoder } from 'meshoptimizer'
await MeshoptEncoder.ready
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder })
const src = 'blender/_export', out = 'public/assets'
fs.mkdirSync(out, { recursive: true })
const only = process.argv.slice(2)
await Promise.all(fs.readdirSync(src).filter(f => !only.length || only.some(o => f.startsWith(o))).map(async f => {
  const p = path.join(src, f), q = path.join(out, f)
  if (f.endsWith('.npz')) return // working files of the light baker
  if (!f.endsWith('.glb') || /^(museum|garage)\.glb/.test(f)) return fs.copyFileSync(p, q) // the two buildings are a few hundred corners: kept exact, so that no light shows through a joint
  const doc = await io.read(p); doc.setLogger(new Logger(Verbosity.SILENT))
  if (f.includes('.track.') ) { // kilometre-wide meshes keep float positions so the road stays exact
    await doc.transform(weld(), prune({ keepAttributes: true }), reorder({ encoder: MeshoptEncoder }), quantize({ pattern: /^(NORMAL|COLOR)/, quantizeNormal: 10, quantizeColor: 8 }))
    doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE })
  } else await doc.transform(dedup({ keepUniqueNames: true }), weld(), prune({ keepAttributes: true }), reorder({ encoder: MeshoptEncoder }), meshopt({ encoder: MeshoptEncoder, level: 'medium', quantizePosition: 14, quantizeNormal: 10, quantizeTexcoord: 12, quantizeColor: 8 }))
  await io.write(q, doc)
  console.log(f.padEnd(24), (fs.statSync(p).size / 1024 | 0) + ' KB ->', (fs.statSync(q).size / 1024 | 0) + ' KB')
}))

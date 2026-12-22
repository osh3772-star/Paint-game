import sys; from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / 'Neoul')]
from preview import *
root = Path(__file__).resolve().parents[2]
for key in ('Inkling', 'InklingVariant', 'Octoling'):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=str(root / f'Assets/Resources/Cast/{key}.fbx'))
    o = next(o for o in bpy.context.scene.objects if o.type == 'MESH'); mat = bpy.data.materials.new('m'); nt = mat.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(root / f'Assets/Resources/Cast/{key}.png')); t.image.alpha_mode = 'CHANNEL_PACKED'
    c = nt.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'Pigment'; mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1
    nt.links.new(t.outputs[0], mul.inputs[6]); nt.links.new(c.outputs[0], mul.inputs[7]); nt.links.new(mul.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .5
    o.data.materials.clear(); o.data.materials.append(mat); cam = studio()
    shoot(cam, root / f'QA/Popo/shoe-{key}.png', (0, 0, .16), (.7, -1, .45), .52, (640, 480)); shoot(cam, root / f'QA/Popo/body-{key}.png', (0, 0, .85), (.3, -1, .1), 1.75, (480, 640))

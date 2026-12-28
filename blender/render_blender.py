import bpy
import math
import os
from mathutils import Vector

# --- Bersihkan scene ---
bpy.ops.wm.read_factory_settings(use_empty=True)

scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 24
scene.cycles.use_denoising = True
scene.render.resolution_x = 720
scene.render.resolution_y = 1280
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 120  # 5 detik
# Blender 5.x tidak lagi menerima FFMPEG di image_settings:
# render sebagai urutan PNG, lalu encode ke MP4 pakai ffmpeg (step workflow).
scene.render.image_settings.file_format = 'PNG'

out_dir = os.path.join(os.getcwd(), 'output')
frames_dir = os.path.join(out_dir, 'frames')
os.makedirs(frames_dir, exist_ok=True)
scene.render.filepath = os.path.join(frames_dir, 'frame_####.png')

# World: latar gelap kebiruan (scene kosong Blender 5 tidak punya World, bikin baru)
if 'World' in bpy.data.worlds:
    world = bpy.data.worlds['World']
else:
    world = bpy.data.worlds.new('World')
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs[0].default_value = (0.02, 0.03, 0.06, 1)
bg.inputs[1].default_value = 1.0

# Lampu matahari + lampu area
sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN'))
sun.data.energy = 3.0
sun.rotation_euler = (math.radians(50), 0, math.radians(30))
scene.collection.objects.link(sun)

area = bpy.data.objects.new('Area', bpy.data.lights.new('Area', 'AREA'))
area.data.energy = 500
area.data.shape = 'DISK'
area.location = (2, -3, 5)
area.rotation_euler = (math.radians(60), 0, math.radians(20))
scene.collection.objects.link(area)

def principled(name, color, roughness=0.4, metallic=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (*color, 1)
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Metallic'].default_value = metallic
    return mat

# Lantai
bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, 0))
floor = bpy.context.object
floor.name = 'Floor'
floor.data.materials.append(principled('FloorMat', (0.08, 0.09, 0.12), 0.8))

# Bola mantul (oranye)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.6, location=(-1.25, 0, 2.2))
ball = bpy.context.object
ball.name = 'Ball'
ball.data.materials.append(principled('BallMat', (1.0, 0.45, 0.1), 0.25))
for frame, z in [(1, 2.2), (13, 0.6), (25, 1.8), (37, 0.6), (49, 1.5), (61, 0.6), (73, 1.2), (85, 0.6), (97, 0.9), (109, 0.6), (120, 0.8)]:
    ball.location.z = z
    ball.keyframe_insert(data_path='location', frame=frame)

# Kubus muter (biru)
bpy.ops.mesh.primitive_cube_add(size=1.2, location=(1.25, 0.3, 0.9))
cube = bpy.context.object
cube.name = 'Cube'
cube.data.materials.append(principled('CubeMat', (0.1, 0.5, 1.0), 0.3, 0.1))
cube.rotation_euler = (0, 0, 0)
cube.keyframe_insert(data_path='rotation_euler', frame=1)
cube.rotation_euler = (0, 0, math.radians(360))
cube.keyframe_insert(data_path='rotation_euler', frame=120)

# Kerucut (hijau), muter pelan berlawanan
bpy.ops.mesh.primitive_cone_add(radius1=0.6, depth=1.4, location=(0.2, -1.2, 0.7))
cone = bpy.context.object
cone.name = 'Cone'
cone.data.materials.append(principled('ConeMat', (0.1, 0.8, 0.3), 0.35))
cone.rotation_euler = (0, 0, 0)
cone.keyframe_insert(data_path='rotation_euler', frame=1)
cone.rotation_euler = (0, 0, math.radians(-180))
cone.keyframe_insert(data_path='rotation_euler', frame=120)

# Tulisan 3D
bpy.ops.object.text_add(location=(0, 0.6, 2.6))
text = bpy.context.object
text.name = 'TitleText'
text.data.body = 'BLENDER VIA\nGITHUB'
text.data.align_x = 'CENTER'
text.data.align_y = 'CENTER'
text.data.size = 0.55
text.data.extrude = 0.08
text.data.materials.append(principled('TextMat', (1.0, 1.0, 1.0), 0.35))
text.rotation_euler = (math.radians(90), 0, 0)  # tegakkan tulisan menghadap kamera (default teks Blender tiduran menghadap atas)
text.location.z = 2.6
text.keyframe_insert(data_path='location', frame=1)
text.location.z = 2.9
text.keyframe_insert(data_path='location', frame=60)
text.location.z = 2.6
text.keyframe_insert(data_path='location', frame=120)

# Kamera: dolly mendekat + lihat ke tengah
bpy.ops.object.camera_add(location=(0, -11, 4.6))
cam = bpy.context.object
cam.name = 'Camera'
scene.camera = cam
def look_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
look_at(cam, (0, 0, 1.6))
cam.keyframe_insert(data_path='location', frame=1)
cam.keyframe_insert(data_path='rotation_euler', frame=1)
cam.location = (0, -9.8, 4.0)
look_at(cam, (0, 0, 1.6))
cam.keyframe_insert(data_path='location', frame=120)
cam.keyframe_insert(data_path='rotation_euler', frame=120)

# Render animasi (urutan PNG)
bpy.ops.render.render(animation=True)
print('RENDER SELESAI:', scene.render.filepath)

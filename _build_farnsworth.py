import bpy, bmesh
from mathutils import Vector

# ---------------- reset ----------------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene; scene.unit_settings.system='METRIC'
col=bpy.data.collections.new('Farnsworth'); scene.collection.children.link(col)

def M(n,rgba,r=0.9,me=0.0):
    m=bpy.data.materials.get(n) or bpy.data.materials.new(n); m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=rgba; b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=me
    m.diffuse_color=rgba; return m
m_trav =M('Travertine',(0.82,0.78,0.68,1),0.6)     # floor/terrace/steps
m_steel=M('WhiteSteel',(0.92,0.92,0.92,1),0.45,0.2)# columns, mullions, roof fascia
m_glass=M('Glass',(0.68,0.80,0.85,1),0.1,0.0)      # web app makes it transparent
m_wood =M('Wood',(0.74,0.58,0.34,1),0.5)           # service core
m_ground=M('Ground',(0.27,0.40,0.18,1),0.95)       # lawn
m_txt  =M('Label',(0.3,0.3,0.35,1),0.5)

# ---------------- dimensions (metres); HOUSE FLOOR TOP = z 0 ----------------
HL,HW=23.5,8.5
HX0,HX1=-HL/2,HL/2; HY0,HY1=-HW/2,HW/2
SLAB=0.25; CLEAR=2.85; ROOF_BOT=CLEAR; ROOF_TOP=CLEAR+SLAB
GROUND=-1.6; TERR_TOP=-1.0

def box(n,sx,sy,sz,x,y,z,m):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z))
    o=bpy.context.active_object; o.name=n; o.scale=(sx,sy,sz)
    bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m)
    for c in o.users_collection: c.objects.unlink(o)
    col.objects.link(o); return o

# ---- site ground ----
box('Ground',70,54,0.2,0,0,GROUND-0.1,m_ground)

# ---- house floor + roof travertine/steel slabs ----
box('Floor',HL,HW,SLAB,0,0,-SLAB/2,m_trav)          # top z=0
box('RoofSlab',HL+0.1,HW+0.1,SLAB,0,0,ROOF_BOT+SLAB/2,m_steel)

# ---- 8 white steel W-columns (outboard of the long edges), 6.1m centres ----
for xs in (-9.15,-3.05,3.05,9.15):
    for ys in (HY0-0.13, HY1+0.13):
        # simple I-section: web + 2 flanges
        box(f'ColWeb_{xs}_{ys}', 0.08,0.20,(ROOF_TOP-GROUND), xs,ys,(GROUND+ROOF_TOP)/2, m_steel)
        box(f'ColFl1_{xs}_{ys}', 0.22,0.04,(ROOF_TOP-GROUND), xs,ys-0.09,(GROUND+ROOF_TOP)/2, m_steel)
        box(f'ColFl2_{xs}_{ys}', 0.22,0.04,(ROOF_TOP-GROUND), xs,ys+0.09,(GROUND+ROOF_TOP)/2, m_steel)

# ---- floor-to-ceiling glass walls (perimeter) + white mullions ----
gt=0.03
box('GlassS',HL,gt,CLEAR,0,HY0,CLEAR/2,m_glass)
box('GlassN',HL,gt,CLEAR,0,HY1,CLEAR/2,m_glass)
box('GlassW',gt,HW,CLEAR,HX0,0,CLEAR/2,m_glass)
box('GlassE',gt,HW,CLEAR,HX1,0,CLEAR/2,m_glass)
# mullions: white verticals along long walls + top/bottom rails
for x in [i for i in range(-11,12,2)]:
    box(f'MulS_{x}',0.06,0.08,CLEAR,x,HY0,CLEAR/2,m_steel)
    box(f'MulN_{x}',0.06,0.08,CLEAR,x,HY1,CLEAR/2,m_steel)
for y in (-3,-1,1,3):
    box(f'MulW_{y}',0.08,0.06,CLEAR,HX0,y,CLEAR/2,m_steel)
    box(f'MulE_{y}',0.08,0.06,CLEAR,HX1,y,CLEAR/2,m_steel)
for wy,nm in ((HY0,'S'),(HY1,'N')):
    box(f'RailB_{nm}',HL,0.10,0.10,0,wy,0.05,m_steel)
    box(f'RailT_{nm}',HL,0.10,0.10,0,wy,CLEAR-0.05,m_steel)

# ---- lower travertine terrace (offset west & south) ----
TX0,TX1=-18.0,-11.75; TY0,TY1=-4.25,2.25
box('Terrace',(TX1-TX0),(TY1-TY0),SLAB,(TX0+TX1)/2,(TY0+TY1)/2,TERR_TOP-SLAB/2,m_trav)
for cx in (TX0+0.5,TX1-0.5):
    for cy in (TY0+0.5,TY1-0.5):
        box(f'TCol_{cx}_{cy}',0.15,0.15,(TERR_TOP-GROUND),cx,cy,(GROUND+TERR_TOP)/2,m_steel)

# ---- steps: grade->terrace (west) and terrace->floor (junction) ----
def steps(x0,x1,y0,y1,z0,z1,n,axis='x'):
    dz=(z1-z0)/n
    for i in range(n):
        if axis=='x':
            w=(x1-x0)/n; xx=x0+w*(i+0.5)
            box(f'Step_{axis}_{i}_{xx:.1f}', w+0.02, (y1-y0), dz+0.02, xx,(y0+y1)/2, z0+dz*(i+0.5), m_trav)
steps(-19.2,-18.0,TY0+0.3,TY1-0.3, GROUND, TERR_TOP, 3)     # grade -> terrace
steps(-12.6,-11.75,-2.0,1.2, TERR_TOP, 0.0, 3)             # terrace -> house floor

# ---- service core (wood) ----
box('Core',6.5,2.6,CLEAR-0.05,1.5,HY1-1.3,(CLEAR-0.05)/2,m_wood)

# ================= renders =================
cam_d=bpy.data.cameras.new('C'); cam=bpy.data.objects.new('C',cam_d); scene.collection.objects.link(cam)
cam.location=Vector((26,-24,14)); d=Vector((0,0,1.2))-cam.location
cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); scene.camera=cam
scene.render.engine='BLENDER_WORKBENCH'; scene.display.shading.light='STUDIO'; scene.display.shading.color_type='MATERIAL'
scene.render.resolution_x=1500; scene.render.resolution_y=1000
scene.render.film_transparent=False
scene.render.filepath=r"C:\Users\maxwi\Desktop\Farnsworth3D\frames\EXT.png"
import os; os.makedirs(r"C:\Users\maxwi\Desktop\Farnsworth3D\frames",exist_ok=True)
bpy.ops.render.render(write_still=True)

# ================= export =================
for o in bpy.data.objects: o.select_set(o.type=='MESH')
bpy.ops.export_scene.gltf(filepath=r"C:\Users\maxwi\Desktop\Farnsworth3D\farnsworth.glb",
                          export_format='GLB',use_selection=True,export_apply=True,export_yup=True)
bpy.ops.wm.save_as_mainfile(filepath=r"C:\Users\maxwi\Desktop\Farnsworth3D\farnsworth.blend")
print("FARNS_DONE objects:",len(col.objects))

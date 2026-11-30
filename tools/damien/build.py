"""BAD-1198. Procedural Damien, derived from the ident cat and Cassandra's SVG.

blender -b --factory-startup -P tools/damien/build.py -- --preview
blender -b --factory-startup -P tools/damien/build.py
No imported models or textures. Ident CAT/CAT_ROOT/bound remain unchanged.
"""
import argparse
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / 'tools' / 'ident'))
import characters as C

OUT = ROOT / 'public' / 'kit' / 'v1' / 'characters' / 'damien'
CACHE = HERE / 'out'


def mesh(name, part, mat, coll, sub=2):
    return C.make_mesh(name, C.single(part), [mat], coll, subsurf=sub)


def curve(name, points, radius, mat, coll):
    data = bpy.data.curves.new(name, 'CURVE')
    data.dimensions = '3D'
    data.bevel_depth = radius
    data.bevel_resolution = 3
    sp = data.splines.new('BEZIER')
    sp.bezier_points.add(len(points) - 1)
    for bp, co in zip(sp.bezier_points, points):
        bp.co = co
        bp.handle_left_type = bp.handle_right_type = 'AUTO'
    ob = bpy.data.objects.new(name, data)
    coll.objects.link(ob)
    data.materials.append(mat)
    return ob


def flat(name, color):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = C.srgb(color)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    return m


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    coll = bpy.data.collections.new('DAMIEN')
    bpy.context.scene.collection.children.link(coll)
    materials = C.build_materials()
    fur = materials['cat']
    # Draven's blue-black sheen; broad highlights, no fur texture at print scale.
    p = fur.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = C.srgb('#0b0b0c')
    p.inputs['Roughness'].default_value = .43
    p.inputs['Coat Weight'].default_value = .08
    p.inputs['Specular IOR Level'].default_value = .22
    accent = materials['red']
    edge = C.material('Damien_outline', C.srgb('#5b5b69'), rough=.7)
    yellow = flat('Damien_yellow', '#d9c937')
    black = flat('Damien_pupils', '#050506')
    # Keep the ident's loft topology, limbs and tail construction. A neutral,
    # planted pose replaces the two gallop extremes for stills only.
    pose = dict(
        spine=[(-.19,0,.23),(-.14,0,.21),(-.075,0,.20),
               (.015,0,.20),(.09,0,.19),(.13,0,.16)],
        head=(-.23,0,.30), pitch=0,
        fl=[(-.13,.19),(-.15,.12),(-.16,.048),(-.185,.014)],
        fr=[(-.12,.19),(-.17,.155),(-.225,.145),(-.265,.143)],
        hl=[(.10,.17),(.10,.10),(.14,.043),(.11,.014)],
        hr=[(.11,.17),(.15,.11),(.185,.045),(.16,.014)],
        tail=[(.13,0,.18),(.23,.01,.19),(.29,.015,.28),
              (.26,.02,.35),(.215,.02,.335)])
    body = C.make_mesh('Damien_ident_body', C.cat_geo(pose, include_tail=False), [fur, black], coll, subsurf=2)
    tail=curve('Damien_tail',pose['tail'],.012,fur,coll)
    tail.data.use_fill_caps=True
    mesh('Damien_tail_tip',C.ellipsoid(pose['tail'][-1],(.0054,)*3),fur,coll)
    for bp,r in zip(tail.data.splines[0].bezier_points,[1.5,1.0,.9,.85,.45]):
        bp.radius=r
    # Broad haunches and planted, flattened paws give the still a readable weight.
    for side in [-1, 1]:
        mesh('Damien_haunch', C.ellipsoid((.095,side*.032,.151),(.051,.038,.060)),fur,coll)
    for key,y in [('fl',-.030),('fr',.030),('hl',-.030),('hr',.030)]:
        x,z=pose[key][-1]
        mesh('Damien_paw',C.ellipsoid((x-.009,y,z),(.028,.020,.014),seg=20,rings=12),fur,coll)
    # The original running head is enclosed by the larger portrait skull.
    mesh('Damien_skull', C.ellipsoid((-.235,0,.31),(.087,.102,.084),seg=32,rings=20),fur,coll)
    for side in [-1, 1]:
        mesh('Damien_cheek', C.ellipsoid((-.273,side*.055,.267),(.043,.052,.030),seg=24,rings=16),fur,coll)
        # Thick triangular ears; inner panels sit on the forward face.
        vs=[(-.26,side*.058,.36),(-.21,side*.109,.363),(-.226,side*.103,.462),
            (-.19,side*.058,.36),(-.17,side*.109,.363),(-.205,side*.103,.462)]
        fs=[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)]
        mesh('Damien_ear', (vs,fs),fur,coll,sub=0)
        a,b,c=[Vector(v) for v in vs[:3]]
        inner=[tuple(a*wa+b*wb+c*wc+Vector((-.001,0,0)))
               for wa,wb,wc in [( .76,.12,.12),(.12,.76,.12),(.12,.12,.76)]]
        mesh('Damien_inner_ear',(inner,[(0,1,2)]),accent,coll,sub=0)
        # Flat top, rounded lower eye: the source drawing's lid cuts off the
        # top third. Surface follows the skull instead of floating eyeballs.
        center=side*.047
        def surface(y,z,offset=.002):
            return -.235-.087*math.sqrt(max(.02,1-(y/.102)**2-((z-.31)/.084)**2))-offset
        # Tessellate along both axes: a fan would cut inside the skull.
        vs=[];faces=[]
        nx,nz=40,12
        for i in range(nx+1):
            u=-1+2*i/nx
            y=center+.027*u
            bottom=.335-.031*math.sqrt(max(0,1-u*u))
            for j in range(nz+1):
                z=.335+(bottom-.335)*j/nz
                vs.append((surface(y,z,.0025),y,z))
        for i in range(nx):
            for j in range(nz):
                k=i*(nz+1)+j
                faces.append((k,k+1,k+nz+2,k+nz+1))
        mesh('Damien_eye',(vs,faces),yellow,coll,sub=0)
        # Curved slit follows the skull and is safely below the flat lid.
        pup=[];faces=[]
        for i in range(33):
            u=-1+2*i/32
            z=.320+.0127*u
            half=.0032*math.sqrt(max(0,1-u*u))
            for y in (center-half,center+half):
                pup.append((surface(y,z,.004),y,z))
        for i in range(32):
            k=i*2;faces.append((k,k+1,k+3,k+2))
        mesh('Damien_slit',(pup,faces),black,coll,sub=0)
        curve('Damien_upper_lid',[(surface(center-.027,.336,.003),center-.027,.336),
            (surface(center,.336,.003),center,.336),
            (surface(center+.027,.336,.003),center+.027,.336)],.0015,fur,coll)
        # Quiet mouth line and only two whiskers per cheek, like the SVG.
        curve('Damien_smirk',[(-.328,side*.004,.277),(-.325,side*.020,.270),
                               (-.316,side*.037,.277+(.003 if side==1 else 0))],.0013,edge,coll)
        for k in range(2):
            curve('Damien_whisker',[(-.321,side*.058,.282-k*.011),
                  (-.317,side*.099,.285-k*.017),(-.299,side*.141,.297-k*.030)],.0009,edge,coll)
    mesh('Damien_nose',([(-.337,-.013,.290),(-.337,.013,.290),(-.342,0,.278),
                          (-.326,0,.286)],[(0,1,2),(0,3,1),(1,3,2),(2,3,0)]),accent,coll,sub=0)
    curve('Damien_philtrum',[(-.339,0,.279),(-.333,0,.274)],.0013,edge,coll)
    root=bpy.data.objects.new('DAMIEN_ROOT',None)
    coll.objects.link(root)
    for ob in list(coll.objects):
        if ob != root:
            ob.parent=root
    root['character']='Damien'
    root['source']='Ident CAT body; Cassandra 2026-11-07 SVG face'
    root['pose']='Planted feet, one paw raised to push; separate from ident gallop'
    return coll, root, (fur,accent,edge)


def aim(ob,target):
    ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()


def stage():
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.samples=48
    sc.cycles.use_denoising=True
    prefs=bpy.context.preferences.addons['cycles'].preferences
    try:
        prefs.compute_device_type='OPTIX'
        prefs.get_devices()
        for d in prefs.devices:
            d.use=d.type=='OPTIX'
        sc.cycles.device='GPU'
    except (TypeError,RuntimeError):
        sc.cycles.device='CPU'
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard'
    sc.view_settings.look='None'
    world=bpy.data.worlds.new('Damien_studio')
    world.use_nodes=True
    world.node_tree.nodes['Background'].inputs['Color'].default_value=(.18,.18,.22,1)
    world.node_tree.nodes['Background'].inputs['Strength'].default_value=.35
    sc.world=world
    for name,loc,power,color,size in [
        ('warm_key',(-.8,-.8,1.2),25,(1,.88,.72),1.0),
        ('cool_rim',(.4,.6,.8),30,(.55,.65,1),.7),
        ('soft_fill',(-.8,.8,.5),20,(.8,.85,1),1.2)]:
        ld=bpy.data.lights.new(name,'AREA'); ld.energy=power;ld.color=color;ld.shape='DISK';ld.size=size
        ob=bpy.data.objects.new(name,ld);sc.collection.objects.link(ob);ob.location=loc;aim(ob,(-.05,0,.23))
    cd=bpy.data.cameras.new('Damien_camera');cd.type='ORTHO'
    cam=bpy.data.objects.new('Damien_camera',cd);sc.collection.objects.link(cam);sc.camera=cam
    return sc,cam


def render(sc,cam,path,size,loc,target,scale):
    sc.render.resolution_x,sc.render.resolution_y=size
    sc.render.resolution_percentage=100
    cam.location=loc;aim(cam,target);cam.data.ortho_scale=scale
    sc.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)


def main():
    global OUT
    argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    ap=argparse.ArgumentParser();ap.add_argument('--preview',action='store_true');args=ap.parse_args(argv)
    if args.preview:
        OUT = CACHE / 'preview'
    OUT.mkdir(parents=True,exist_ok=True);CACHE.mkdir(exist_ok=True)
    coll,root,mats=build()
    sc,cam=stage()
    # Rebuildable model stays outside public/; only the code and final PNGs ship.
    n=768 if args.preview else 2048
    render(sc,cam,OUT/'damien-hero.png',(n,n),(-1,-.85,.64),(-.02,0,.23),.73)
    bpy.ops.wm.save_as_mainfile(filepath=str(CACHE/'damien.blend'),compress=True)
    for label,loc in [('front',(-1.4,0,.30)),('left',(0,-1.4,.30)),
                      ('back',(1.4,0,.30)),('right',(0,1.4,.30))]:
        render(sc,cam,CACHE/f'{label}.png',(n,n),loc,(0,0,.23),.73)
    render(sc,cam,OUT/'damien-avatar.png',(512,512),(-1.5,-.12,.36),(-.24,0,.352),.31)
    # Face-only shirt: hide the body completely; no floor, shadows or backdrop.
    for ob in coll.objects:
        if ob.name.startswith(('Damien_ident_body','Damien_haunch','Damien_paw','Damien_tail')):
            ob.hide_render=True
    print_black=flat('Damien_print_black','#080809')
    print_grey=flat('Damien_print_grey','#5b5b69')
    for ob in coll.objects:
        if ob.type not in {'MESH','CURVE'}:
            continue
        for slot in ob.material_slots:
            if slot.material==mats[0]:slot.material=print_black
            elif slot.material in mats[1:]:slot.material=print_grey
    n=1024 if args.preview else 4096
    render(sc,cam,OUT/'shirt-damien.png',(n,n),(-1.5,0,.35),(-.24,0,.352),.34)
    print('DAMIEN_OUTPUT',OUT)


if __name__=='__main__':
    main()

"""Native display specimens, never an optical graph or a measurement."""
from math import radians, sin
from pathlib import Path
from hashlib import sha256
import bpy
from mathutils import Vector as V, Quaternion
from bpy_extras.object_utils import world_to_camera_view
from layout import KINDS, Z, check
from catalog import NEW, STANDARD
from hardware import Parts, X, palette, material
from scene import board, channel_material, collection, illuminate, overlaps, studio_view
from studio import legend_name, title_font
from checks import glyphs, complete_layer, rings_intact, evaluate_for_readback, catalog_check
from hardware import seal


ROWS=(
    ('Circular optics', ('hwp','qwp','polarizer','filter','lens','mirror')),
    ('Crystals & glass', ('bbo','linbo3','yvo4','bs','pbs','prism','relay')),
    ('Sources & receivers', ('laser','apd','detector','stop')),
    ('Supports & symbols', ('mount','stage','beam','arrow','cut')),
)
NAMES={'mount':'Mount','stage':'Translation stage','beam':'Beam','arrow':'Direction','cut':'Cut',
       'polarizer':'Polarizer','filter':'Filter','lens':'Lens','mirror':'Mirror','prism':'Prism',
       'relay':'Relay','laser':'Laser','detector':'Detector'}
V2_ROWS=(
    ('Waveplates', ('hwp','hwp_array','qwp','qwp_array','polarizer')),
    ('Beam control', ('bs','pbs','npbs','ppbs','mirror','prism')),
    ('Crystals', ('bd','compensator','bbo','linbo3','yvo4','relay')),
    ('Optics & detection', ('laser','lens','filter','apd','detector','stop')),
    ROWS[-1],
)


def rows(cfg):
    return V2_ROWS if cfg.get('standard')==STANDARD else ROWS
WIDTH,PITCH=21.,3.9
MOUNT_HEIGHT=1.25
HEIGHT=PITCH*len(ROWS)
ELEVATION=radians(41)
ROT=Quaternion(X,radians(90)-ELEVATION)
OVERLAY=WIDTH*.68  # Keep the lower captions in front of the tilted tabletop too.


def specimens(group,cfg):
    mats=palette(cfg)
    plane=cfg.get('plane',MOUNT_HEIGHT)
    radius=cfg.get('radius',.068)
    color=cfg.get('channel_defaults',{}).get('reference','#398AFF')
    mats['core']=channel_material('Path','sample',color,glow=cfg.get('power',2.25))
    mats['haze']=channel_material('Glow','sample',color,glow=1.2,glass=.83)
    for _,kinds in rows(cfg):
        for k in kinds:
            root=bpy.data.objects.new('Sample / '+k,None)
            group.objects.link(root)
            root['kind']=k
            # Face the viewer, with a visible side. No connection/port IDs.
            root.rotation_euler.z=radians(136 if k in ('apd','detector','stop') else
                                          -20 if k in ('bs','pbs','npbs','ppbs','prism','relay') else
                                          -63 if k=='bd' else -46)
            parts=Parts(group,mats,root)
            if k in ('mount','stage'):
                parts.post(0,0,plane,k=='stage')
            elif k in ('beam','arrow'):
                root.rotation_euler.z=radians(19)
                if k=='beam':
                    parts.drum(V(),radius,2.35,'core',bevel=0,n=24)
                    parts.drum(V(),radius*cfg.get('halo',2.15),2.35,'haze',bevel=0,n=24)
                else:
                    parts.drum(-.35*X,.055,1.56,'core',bevel=0,n=24)
                    parts.drum(.78*X,.24,.7,'core',tip=.003,bevel=0,n=24)
            else:
                # Illustrative dimensions only. Reuse production meshes.
                node={'kind':k,'id':k}
                if k=='relay':
                    node.update(depth=.64,aperture=.97)
                if k=='bd':
                    node.update(depth=1.4,aperture=.82)
                if k in ('hwp_array','qwp_array'):
                    node.update(depth=.058,aperture=1.04)
                if k=='pbs' and cfg.get('standard')==STANDARD:
                    node['stage']=True
                face=parts.port(node,plane,None)
                del face['face']
            if k=='cut':
                root.scale=(2.6,)*3
            root.location.z=plane
    bpy.context.view_layer.update()
    if cfg.get('standard')==STANDARD:
        for root in [o for o in group.objects if not o.parent and o['kind'] not in ('beam','arrow')]:
            seal(root)
    for row,(_,kinds) in enumerate(rows(cfg)):
        for i,k in enumerate(kinds):
            root=group.objects['Sample / '+k]
            pts=[ROT.inverted()@(o.matrix_world@V(c)) for o in root.children for c in o.bound_box]
            x,y,_=zip(*pts)
            root.location.x=(i-(len(kinds)-1)/2)*(WIDTH-1)/len(kinds)-(min(x)+max(x))/2
            root.location.y=(PITCH*(len(rows(cfg))/2-row-.5)-(min(y)+max(y))/2)/sin(ELEVATION)


def sheet(s, cfg, font):
    height=PITCH*len(rows(cfg))
    if cfg.get('standard')==STANDARD:
        s['atlas_standard']=STANDARD
    dark=s.name=='bench'
    studio=collection('Studio / '+s.name,s.collection)
    cam=bpy.data.objects.new('Sheet camera',bpy.data.cameras.new('Orthographic'))
    studio.objects.link(cam)
    s.camera=cam
    cam.data.type='ORTHO'
    cam.data.ortho_scale=WIDTH
    cam.rotation_euler=ROT.to_euler()
    cam.location=ROT@(40*Z)
    w=cfg.get('width',3840)
    s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=w,round(w*height/WIDTH),100
    board(Parts(studio,palette(cfg)),V(),WIDTH*1.45,dark,cfg)
    illuminate(s,studio,Z,WIDTH,dark)
    labels=collection('Annotations / '+s.name,s.collection)
    ink=material('Ink','#f6fbff' if dark else '#152435',glow=2.4 if dark else .65)
    rule=material('Rule','#7391A7' if dark else '#7A92A5',glow=.8)
    overlay=Parts(labels,{'rule':rule})
    def label(title,kind,x,y,size,align='CENTER'):
        curve=bpy.data.curves.new(title,'FONT')
        curve.body=title
        curve.align_x,curve.align_y=align,'CENTER'
        curve.size=size
        title_font(labels,curve,font)
        curve.materials.append(ink)
        o=overlay.place(bpy.data.objects.new(title,curve),ROT@V((x,y,OVERLAY)),ROT,'label')
        o['category'],o['owner']='atlas',kind
        o.visible_shadow=o.visible_glossy=o.visible_diffuse=False
    for j,(name,kinds) in enumerate(rows(cfg)):
        y=height/2-PITCH*j
        label(f'{j+1:02}   {name}',name,-9.95,y-.38,.43,'LEFT')
        line=overlay.box(ROT@V((2.45,y-.38,OVERLAY)),(15,.012,.008),'rule',0,ROT,role='divider')
        line.visible_shadow=line.visible_glossy=line.visible_diffuse=False
        for i,k in enumerate(kinds):
            x=(i-(len(kinds)-1)/2)*(WIDTH-1)/len(kinds)
            label(NAMES.get(k,legend_name(k)),k,x,y-PITCH+.48,.44)


def _support(root,k,dg,platform,top):
    feet=[o.evaluated_get(dg) for o in root.children if o.get('foot')==k]
    posts=[o.evaluated_get(dg) for o in root.children if o.get('post')==k]
    check(len(feet)==len(posts)==1,'Atlas support: '+k)
    foot,post=feet[0],posts[0]
    points=[foot.matrix_world@v.co for v in foot.data.vertices]
    check(points and abs(min(p.z for p in points)-top)<1e-4,'Atlas base contact: '+k)

    # Probe actual surfaces: a single central ray can land inside a tapped hole.
    def hits(ob,p,z):
        if abs(ob.matrix_world.to_3x3().determinant())<1e-12:
            return False
        inv=ob.matrix_world.inverted()
        hit,q,_,_=ob.ray_cast(inv@p,inv.to_3x3()@(-Z))
        return hit and abs((ob.matrix_world@q).z-z)<1e-4
    check(any(hits(ob,p+.001*Z,top) for p in points if abs(p.z-top)<1e-4
              for ob in platform),'Atlas base contact: '+k)
    # Offset posts (e.g. laser) and stages need not sit at the specimen origin.
    axis=post.matrix_world@(sum(map(V,post.bound_box),V())/8)
    check(min(post.dimensions)>1e-5 and hits(foot,axis,max(p.z for p in points)),
          'Atlas post off base: '+k)
    # Projection alone cannot tell whether a shaft still reaches both seats.
    local=root.evaluated_get(dg).matrix_world.inverted()@post.matrix_world
    shaft=[local@v.co for v in post.data.vertices]
    check(shaft and 'mount_center' in post and 'mount_length' in post,'Atlas post reference: '+k)
    lo,hi=(V([fn(a) for a in zip(*shaft)]) for fn in (min,max))
    check(((lo+hi)/2-V(post['mount_center'])).length<1e-4 and
          abs(hi.z-lo.z-post['mount_length'])<1e-4,'Atlas post seating: '+k)


def readback(s):
    labels=s.collection.children['Annotations / '+s.name]
    with evaluate_for_readback(s,labels,s.collection.children['Specimens'],
                               s.collection.children['Studio / '+s.name]):
        return _readback(s,labels)


def _readback(s,labels):
    group=s.collection.children['Specimens']
    v2=s.get('atlas_standard')==STANDARD
    table=V2_ROWS if v2 else ROWS
    expected={k:NAMES.get(k,legend_name(k)) for _,ks in table for k in ks}
    check(set(expected)==(KINDS if v2 else KINDS-NEW) | set(NAMES),'Atlas coverage')
    roots={o['kind']:o for o in group.objects if not o.parent}
    check(roots.keys()==expected.keys() and len(roots)==sum(not o.parent for o in group.objects),
          'Missing or duplicate atlas specimen')
    studio=s.collection.children['Studio / '+s.name]
    required={o.name for col in (group,labels,studio) for o in col.objects if o.type in ('MESH','FONT')}
    complete_layer(s,required,(group,labels,studio))
    proof=glyphs(labels)
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    render=s.render
    camera=s.camera.data
    check(camera.type=='ORTHO','Expected orthographic atlas')
    toward=s.camera.matrix_world.to_quaternion()@Z
    alerts=[]
    fonts=[o for o in labels.objects if o.type=='FONT']
    titles={**expected,**{n:f'{i+1:02}   {n}' for i,(n,_) in enumerate(table)}}
    check(len(fonts)==len(titles) and {o['owner']:o.data.body for o in fonts}==titles,'Atlas caption mismatch')
    def bounds(objects):
        points=[world_to_camera_view(s,s.camera,e.matrix_world@V(c))
                for o in objects for e in [o.evaluated_get(dg)] for c in e.bound_box]
        check(points and all(0<p.x<1 and 0<p.y<1 and camera.clip_start<=p.z<=camera.clip_end
                            for p in points),'Cropped atlas item or depth clip')
        if render.use_border:
            check(all(render.border_min_x<=p.x<=render.border_max_x and
                      render.border_min_y<=p.y<=render.border_max_y for p in points),'Atlas render border')
        return tuple(fn(p[j] for p in points) for fn in (min,max) for j in (0,1))
    boxes=[]
    # Test the evaluated mating surfaces, not nominal parent origins.
    platform=[o.evaluated_get(dg) for o in studio.objects if o.get('role')=='platform']
    check(platform and all(not o.hide_render and o.visible_camera for o in platform),'Missing atlas platform')
    top=max((ob.matrix_world@V(c)).z for ob in platform for c in ob.bound_box)
    for k,root in roots.items():
        if v2 and k not in ('beam','arrow'):
            catalog_check(root,dg)
        if k not in ('beam','arrow','cut'):
            _support(root,k,dg,platform,top)
        if not rings_intact(root,dg):
            alerts.append('identifier ring: '+k)
    for o in fonts:
        k=o['owner']
        check(o.visible_camera and not o.hide_render,'Obscured caption: '+k)
        box=bounds([o])
        if (box[3]-box[1])*render.resolution_y*render.resolution_percentage/100<8:
            alerts.append('Small caption: '+k)
        boxes.append(box)
        if k in roots:
            children=roots[k].children
            if k in KINDS:
                check([ob['optic_type'] for ob in children if 'optic_type' in ob]==[k],
                      'Wrong atlas optic: '+k)
            check(all(not ob.hide_render and ob.visible_camera for ob in children),'Hidden sample: '+k)
            model=bounds(children)
            check(abs(model[0]+model[2]-box[0]-box[2])<.02 and
                  0<model[1]-box[3]<.08,'Caption detached: '+k)
            boxes.append(model)
    check(not any(overlaps(a,b) for i,a in enumerate(boxes) for b in boxes[:i]),'Atlas overlap')
    # The disjoint projections above exclude specimen occlusion. Only labels
    # close to the tabletop need ray tests; height alone is not an occlusion.
    for o in fonts:
        ev=o.evaluated_get(dg)
        if toward.z>0 and all((ev.matrix_world@V(c)).z>top for c in ev.bound_box):
            continue
        mesh=ev.to_mesh()
        try:
            for face in mesh.polygons:
                p=ev.matrix_world@face.center
                depth=(s.camera.matrix_world.translation-p).dot(toward)
                hit=s.ray_cast(dg,p+toward*1e-5,toward,distance=max(0,depth-camera.clip_start-1e-5))
                check(not hit[0],'Obscured caption: '+o['owner'])
        finally:
            ev.to_mesh_clear()
    return dict(specimens=len(roots),labels=len(fonts),check_glyphs_visually=proof,review=alerts,
                font_fallbacks=[o.data.body for o in fonts if o.data.get('legend_fallback')])


def make_atlas(cfg,out,report):
    old=bpy.context.scene
    first=bpy.data.scenes.new('Catalog')
    bpy.context.window.scene=first
    bpy.data.scenes.remove(old)
    group=collection('Specimens',first.collection)
    specimens(group,cfg)
    font=bpy.data.fonts.load(str(Path(cfg['font']).absolute())) if cfg.get('font') else None
    names=['light','bench'] if cfg['style']=='both' else [cfg['style']]
    for i,name in enumerate(names):
        s=studio_view(None if i else first,name,cfg)
        if i:
            s.collection.children.link(group)
        sheet(s,{**cfg,**cfg.get(name,{})},font)
    file=out/'atlas.blend'
    check(not file.exists(),'Atlas exists')
    bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True,relative_remap=False)
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
    report['reopened_sha256']=sha256(file.read_bytes()).hexdigest()
    report['views']={name:readback(bpy.data.scenes[name]) for name in names}
    for name,view in report['views'].items():
        if view['review']:
            report['notes'].append(name+' atlas: '+', '.join(view['review']))

"""Background only: -- path/to/a/both-style/default/splitter.blend. No scene writes."""
import json
import sys
from pathlib import Path
import bpy
import bmesh
from math import pi
from mathutils import Quaternion, Vector
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
assert bpy.app.background and not bpy.data.filepath
f=Path(sys.argv[sys.argv.index('--')+1]).resolve(strict=True)
from appearance import review
from checks import inspect
def reload_case():
    bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
    global s,d,foot,glass,ray,glow,icon,body
    s=bpy.data.scenes['light']
    bpy.context.window.scene=s
    d=json.loads(s['optical_layout'])['layout']
    def first(role):return next(o for o in s.objects if o.get('role')==role)
    foot=next(o for o in s.objects if 'foot' in o)
    glass=next(o for o in s.objects if o.get('role')=='optic' and o.active_material.name=='glass')
    ray=first('ray')
    glow=first('glow')
    icon=first('miniature')
    body=next(o for o in s.objects if o.parent and o.parent.get('kind')=='laser' and o.dimensions.x>1.5 and o.dimensions.z>.6)
def shader(o):return o.active_material.node_tree.nodes.get('Principled BSDF')
def change(k):
    if k=='no_foot':bpy.data.objects.remove(foot,do_unlink=True)
    if k=='plastic':shader(foot).inputs['Metallic'].default_value=0
    if k=='opaque':
        n=glass.active_material.node_tree.nodes
        n.get('Mix Shader').inputs[0].default_value=0
        shader(glass).inputs['Transmission Weight'].default_value=0
    if k=='top':s.camera.rotation_euler=(.01,0,0)
    if k=='shadows':
        for o in s.objects:
            if o.type=='LIGHT':o.data.use_shadow=False
    if k=='thick':ray.scale.x=ray.scale.y=6
    if k=='flatten':icon.scale.z=0
    if k=='blowout':s.view_settings.exposure=5
    if k=='halo':shader(glow).inputs['Emission Strength'].default_value=40
    if k=='only_light':s.cycles.samples=1
    if k=='lost_support':foot.location.z+=.25
    if k=='weak_light':s.render.resolution_percentage=40
    if k=='disconnected':
        ramp=shader(ray).inputs['Emission Color']
        ray.active_material.node_tree.links.remove(ramp.links[0])
    if k=='mini_flat':icon.scale.z*=.001
    if k=='body_plastic':
        body.data.materials[0]=body.active_material.copy()
        shader(body).inputs['Metallic'].default_value=0
    if k=='glass_removed':glass.data.materials[0]=body.active_material
    if k=='ghost':
        for o in s.objects:
            if o.get('role')=='glow':o.hide_render=True
    if k=='no_contact':foot.visible_shadow=False
    if k=='simplify':s.render.use_simplify=True
    if k=='lost_icon':icon.location.x+=50
    if k=='swap_models':
        anchors={o['owner']:o.location.copy() for o in s.objects if o.get('category')=='legend'}
        delta=anchors['laser']-anchors['mirror']
        for o in s.objects:
            if o.get('role')=='miniature' and o.get('kind') in ('laser','mirror'):
                o.location+=delta*(1 if o['kind']=='mirror' else -1)
    if k=='giant_halo':glow.scale.x*=20
    if k=='dark':shader(ray).inputs['Emission Strength'].default_value=0
    if k=='post':next(o for o in s.objects if 'post' in o).location.z-=.45
    if k=='short_post':next(o for o in s.objects if 'post' in o).scale.z*=.1
    if k=='fixed_base':
        mesh=next(o for o in s.objects if 'post' in o).data
        bottom=min(v.co.z for v in mesh.vertices)
        for v in mesh.vertices:
            v.co.z=bottom+.25*(v.co.z-bottom)
        mesh.update()
    if k=='short_glow':glow.scale.z*=.03
    if k.startswith(('ellipse_','fine_')):
        core=s.objects['Ray.L.out']
        halo=next(o for o in s.objects if o.get('role')=='glow' and o['segment']==core['segment'])
        q=halo.rotation_quaternion.copy()
        if k.startswith('ellipse_'):
            halo.scale.x=.4
            if k!='ellipse_halo_only':
                core.scale.x=.4
            roll={'ellipse_aligned':0,'ellipse_half':pi,'ellipse_cross':pi/2,'ellipse_halo_only':0}[k]
            halo.rotation_quaternion=q@Quaternion((0,0,1),roll)
        else:
            for o in (core,halo):
                o.scale.x=o.scale.y=.001/.044
            # Half-length 1.8, radial gap .00115. Each small change alone fits
            # within tolerance; together they exceed it at one of the two ends.
            angle,offset={'fine_tilt':(.0012,0),'fine_aligned':(.0002,0),
                          'fine_angle':(.000667,0),'fine_offset':(0,.000095),
                          'fine_both':(.000667,.000095),'fine_other_end':(.000667,-.000095)}[k]
            halo.location+=q@Vector((0,-offset,0))
            halo.rotation_quaternion=q@Quaternion((1,0,0),angle)
    if k=='duplicate_glow':
        halos={o['segment']:o for o in s.objects if o.get('role')=='glow'}
        group=halos['M.R'].users_collection[0]
        group.objects.unlink(halos['M.R'])
        group.objects.link(halos['S.R'].copy())
    if k in ('cross_glow','reverse_glow'):
        angle=pi/2 if k=='cross_glow' else pi
        glow.rotation_quaternion=glow.rotation_quaternion@Quaternion((1,0,0),angle)
    # In the default splitter projection these trim only the outer housing,
    # leaving optical faces, rays, labels and the entire legend in view.
    if k=='housing_depth':s.camera.data.clip_end=44.4
    if k=='housing_region':
        s.render.use_border=True
        s.render.use_crop_to_border=True
        s.render.border_min_x=.14
    if k=='rotate_icon':
        shaft=next(o for o in s.objects if o.get('role')=='miniature' and 'post' in o['sample_of'])
        # Hidden collections may not have evaluated matrices on reopen.
        shaft.rotation_quaternion=shaft.rotation_quaternion@Quaternion((1,0,0),pi/2)
    if k in ('region','full_region','disabled_region'):
        s.render.use_border=k!='disabled_region'
        s.render.use_crop_to_border=True
        s.render.border_min_x=0 if k=='full_region' else .8
    if k=='reverse':
        a=next(o for o in s.objects if o.get('role')=='arrow')
        a.rotation_quaternion=a.rotation_quaternion@Quaternion((1,0,0),pi)
    if k=='missing':
        bpy.data.objects.remove(next(o for o in s.objects if o.get('role')=='arrow'),do_unlink=True)
    if k=='face':next(o for o in s.objects if o.get('face')=='S').visible_camera=False
    if k=='same_pixels':
        s.render.resolution_x*=2
        s.render.resolution_y*=2
        s.render.resolution_percentage=50
    if k=='rename':shader(ray).name='User surface'
    bpy.context.view_layer.update()
cases=dict(no_foot='mount',plastic='metal',opaque='glass',top='flat view',shadows='contact',thick='beam',flatten='legend',
    blowout='exposure',halo='halo',only_light='lower quality',lost_support='contact',weak_light='lower quality',
    disconnected='beam',mini_flat='legend',body_plastic='metal',glass_removed='glass',ghost='halo',no_contact='contact',simplify='simplification',
    short_post='mount',fixed_base='mount',short_glow='halo',rotate_icon='legend',region='render border')
reload_case()
for view in bpy.data.scenes:
    assert review(view,d)['status']=='CHECKED',review(view,d)
missed=[]
for case,token in cases.items():
    reload_case()
    change(case)
    result=review(s,d)
    print('CASE',case,result['alerts'],flush=True)
    if token not in str(result['alerts']): missed.append(case)
assert not missed, missed
print('Detected',len(cases),'studio faults; both clean controls accepted.',flush=True)
for k,alert in [('full_region',None),('disabled_region',None),
                ('fine_aligned',None),('fine_tilt','halo'),('duplicate_glow','halo'),
                ('ellipse_aligned',None),('ellipse_half',None),('ellipse_cross','halo'),('ellipse_halo_only','halo'),
                ('fine_angle',None),('fine_offset',None),('fine_both','halo'),('fine_other_end','halo'),
                ('housing_region','render border'),('reverse_glow',None),('cross_glow','halo'),
                ('lost_icon','3D legend'),('swap_models','3D legend'),('giant_halo','halo'),
                ('post','mount'),('dark','beam profile'),('same_pixels',None),('rename',None)]:
    reload_case()
    change(k)
    inspect(s,d)
    r=review(s,d)
    assert (any(a.startswith(alert) for a in r['alerts']) if alert else r['status']=='CHECKED'),(k,r)
    print('STUDIO',k,r['alerts'])

# Same native cross-section, different editing operations. Check the actual
# half-width as well as the warning, so an inactive edit cannot pass silently.
def section(name,outer,inner):
    inspect(s,d)
    result=review(s,d)
    dg=bpy.context.evaluated_depsgraph_get()
    for obj,expected in ((halo,outer),(core,inner)):
        actual=obj.evaluated_get(dg).dimensions.x/2
        assert abs(actual-expected)<1e-6,(name,actual,expected)
    assert result['alerts']==(['halo'] if outer<inner else []),(name,result)
    print('SECTION',name,result['alerts'],flush=True)

def key_x(obj,factor):
    if not obj.data.shape_keys:obj.shape_key_add(name='Basis')
    key=obj.shape_key_add(name='Width',from_mix=False)
    for p in key.data:p.co.x*=factor
    key.value=1
    return key

reload_case()
core=s.objects['Ray.L.out']
halo=next(o for o in s.objects if o.get('role')=='glow' and o['segment']==core['segment'])
halo.scale.x=.4
section('object',.03784,.044)
expand=key_x(halo,2.5)
section('compensated',.0946,.044)
halo.scale.x=1
expand.value=0
narrow=key_x(halo,.4)
section('key',.03784,.044)
narrow.value=0
wide=key_x(core,2.3)
section('wide_core',.0946,.1012)
wide.value=0
section('keys_off',.0946,.044)

# Two displacements implement x -> x + 1.2r*(.5-x/(2r)) - .6r = .4x.
weights=halo.vertex_groups.new(name='Across')
radius=max(v.co.x for v in halo.data.vertices)
for v in halo.data.vertices:
    weights.add([v.index],.5-v.co.x/(2*radius),'REPLACE')
for group,strength in ((weights.name,1.2*radius),('',-.6*radius)):
    mod=halo.modifiers.new('Width','DISPLACE')
    mod.direction='X'
    mod.mid_level=0
    mod.strength=strength
    mod.vertex_group=group
section('modifier',.03784,.044)
for mod in halo.modifiers:mod.show_render=mod.show_viewport=False
section('modifiers_off',.0946,.044)

# Rigid tilt baked into the mesh must not turn a side into a cap or make
# the local bounding box masquerade as the optical length.
reload_case()
halo=next(o for o in s.objects if o.get('role')=='glow' and o['segment']=='L.out')
origin=halo.location.copy()
q=halo.rotation_quaternion.copy()
basis=halo.shape_key_add(name='Basis')
edit=halo.shape_key_add(name='Geometry')

def check_drum(name,warn):
    inspect(s,d)
    result=review(s,d)
    assert result['alerts']==(['halo'] if warn else []),(name,result)
    print('DRUM',name,result['alerts'],flush=True)
    ev=halo.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return [ev.matrix_world@v.co for v in ev.data.vertices]

for width,angle,warn in [(1,.0001,False),(1,.0012,False),(1,.0016,True),
                         (.4,.000024,True),(.4,-.000024,True)]:
    rot=Quaternion((0,1,0),angle)
    halo.scale.x=width
    halo.rotation_quaternion=q@rot
    edit.value=0
    reference=check_drum(('object',width,angle),warn)
    halo.rotation_quaternion=q
    for v,t in zip(basis.data,edit.data):
        t.co=rot@Vector((v.co.x*width,v.co.y,v.co.z))
        t.co.x/=width
    edit.value=1
    actual=check_drum(('key',width,angle),warn)
    assert len(reference)==len(actual) and max((a-b).length for a,b in zip(reference,actual))<1e-6

halo.scale.x=1
shift=Vector((.002,0,0))
for v,t in zip(basis.data,edit.data):t.co=v.co+shift
check_drum('shifted section',True)
halo.location=origin-q@shift
check_drum('compensated origin',False)
halo.location=origin
for v,t in zip(basis.data,edit.data):t.co=Vector((v.co.x,v.co.y,.99*v.co.z))
check_drum('shortened section',True)
rot=Quaternion((1,0,0),pi/2)
for v,t in zip(basis.data,edit.data):t.co=rot@v.co
halo.rotation_quaternion=q@rot.inverted()
check_drum('different local axis',False)
halo.rotation_quaternion=q
for v,t in zip(basis.data,edit.data):
    t.co=v.co
    if t.co.z>0:t.co.xy*=.86
check_drum('tapered halo',True)

reload_case()
halo=glow
bm=bmesh.new()
bm.from_mesh(halo.data)
bm.faces.remove(next(face for face in bm.faces if len(face.verts)==4))
bm.to_mesh(halo.data)
bm.free()
check_drum('open wall',True)

for k,message in [('reverse','Arrow direction'),('missing','Missing arrow'),('face','Camera visibility'),
                  ('housing_depth','Depth clip')]:
    reload_case()
    change(k)
    try:
        inspect(s,d)
    except ValueError as e:
        assert message in str(e),e
        print('BLOCKED',k,str(e))
    else:
        raise AssertionError(k)

# A dedicated finish must not tint shared laser or splitter hardware.
from hardware import palette
base=palette({})
old=palette({'materials':{'blue':'#123456','violet':'#ABCDEF'}})
specific=palette({'materials':{'ring_hwp':'#FECD12','crystal_bbo':'#AACC11'}})
def color(p,key):
    return tuple(p[key].diffuse_color)
assert color(old,'ring_hwp')==color(old,'blue')
assert color(old,'ring_filter')==color(old,'crystal_bbo')==color(old,'violet')
for key in ('blue','violet','glass','ring_filter'):
    assert color(base,key)==color(specific,key)
for key in ('ring_hwp','crystal_bbo'):
    assert color(base,key)!=color(specific,key)
for key in base:
    if key.startswith('ring_'):
        assert base[key].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value==0
print('STUDIO dedicated finishes and legacy overrides OK')

# Rebuild in memory only. No pre-existing atlas or workstation font is required.
from atlas import specimens, sheet, readback
from scene import collection, studio_view, build
from layout import Z

def rejects(action,reason):
    try:
        action()
    except ValueError as error:
        assert reason in str(error),error
    else:
        raise AssertionError(reason)

bpy.ops.wm.read_factory_settings(use_empty=True)
s=studio_view(bpy.context.scene,'light',{})
group=collection('Specimens',s.collection)
specimens(group,{})
sheet(s,{},None)
def atlas_check():
    return readback(s)['review']
assert not atlas_check()
for kind in ('mount','stage'):
    root=group.objects['Sample / '+kind]
    root.location.z-=.07
    rejects(atlas_check,'base contact')
    root.location.z+=.07
    foot=next(o for o in root.children if o.get('foot'))
    foot.location.x+=.8
    rejects(atlas_check,'post off base')
    foot.location.x-=.8
    post=next(o for o in root.children if o.get('post'))
    post.scale.z=.25
    rejects(atlas_check,'post seating')
    post.scale.z=1
    post.location.z+=.25
    rejects(atlas_check,'post seating')
    post.location.z-=.25
table=next(o for o in s.objects if o.get('role')=='platform')
for item in (foot,table,group,s.view_layers[0].layer_collection.children['Specimens']):
    item.hide_viewport=True
    assert not atlas_check() and item.hide_viewport
    foot.hide_render=True
    rejects(atlas_check,'Hidden sample')
    assert item.hide_viewport and foot.hide_render
    foot.hide_render=item.hide_viewport=False
table.location.x+=100
rejects(atlas_check,'base contact')
table.location.x-=100
ring=next(o for o in group.objects if o.get('identifier_ring'))
ring.scale=(0,0,0)
assert atlas_check()==['identifier ring: '+ring.parent['kind']]
ring.scale=(1,1,1)
q=ring.rotation_quaternion.copy()
ring.rotation_quaternion=q@Quaternion(Z,.23)
assert not atlas_check()
ring.rotation_quaternion=q

def widen_bore(parent):
    rim=next(o for o in parent.children if o.get('identifier_ring') and o.location.x>0)
    _,_,outer,inner=rim['ring_seat']
    rim.shape_key_add(name='Basis')
    key=rim.shape_key_add(name='Wider bore')
    for v in key.data:
        if v.co.xy.length<(inner+outer)/4:
            v.co.xy=v.co.xy.normalized()*(outer/2-.002)
    key.value=1
    return key

widened=widen_bore(group.objects['Sample / hwp'])
assert atlas_check()==['identifier ring: hwp']
widened.value=0
assert not atlas_check()
for col in (group,s.collection.children['Annotations / light']):
    col.hide_render=True
    rejects(atlas_check,'Render layer')
    col.hide_render=False
branch=s.view_layers[0].layer_collection.children['Specimens']
branch.exclude=True
rejects(atlas_check,'Render layer')
branch.exclude=False
s.camera.data.clip_end=30
rejects(atlas_check,'depth clip')
s.camera.data.clip_end=1000
s.render.use_border=True
s.render.border_max_x=.4
rejects(atlas_check,'render border')
s.render.use_border=False
cut=next(o for o in s.objects if o.get('owner')=='cut')
labels=s.collection.children['Annotations / light']
labels.hide_viewport=True
assert not atlas_check() and labels.hide_viewport
cut.scale.x=-1
rejects(atlas_check,'mirrored')
assert labels.hide_viewport
cut.scale.x=1
labels.hide_viewport=False
cut.is_holdout=True
rejects(atlas_check,'Render layer')
cut.is_holdout=False
original=cut.location.copy()
eye=s.camera.matrix_world.to_quaternion()@Z
cut.location=original-eye*((original.z-.45)/eye.z)
assert not atlas_check()
cut.location=original-eye*((original.z+.2)/eye.z)
rejects(atlas_check,'Obscured caption')
cut.location=original
cut.data.size/=30
assert atlas_check()==['Small caption: cut']
cut.data.size*=30
assert not atlas_check()
print('ATLAS contacts, projection, render inclusion and small print OK')

# The shared-plate examples use strips. Keep the five round carriers under
# test both on a real beam path and in the distributed atlas.
def ring_controls(scene,alerts,atlas=False):
    rings=[o for o in scene.objects if o.get('identifier_ring')]
    carriers={r.parent for r in rings}
    assert len(rings)==15 and len(carriers)==5
    assert {p['kind'] for p in carriers}=={'hwp','qwp','filter','lens','polarizer'}
    for parent in carriers:
        bands=[r for r in rings if r.parent==parent]
        assert len(bands)==3
        ring=bands[0]
        target=parent['kind'] if atlas else parent.name.removeprefix('Port.')
        seat=list(ring['ring_seat'])
        del ring['ring_seat']
        assert 'identifier ring: '+target in alerts()
        ring['ring_seat']=seat
        assert not alerts()
        start=ring.location.x
        ring.location.x+=.1
        if atlas:
            rejects(alerts,'Catalog seating: '+ring.name)
        else:
            assert 'identifier ring: '+target in alerts()
        ring.location.x=start
        assert not alerts()
    print('RINGS',scene.name,'atlas' if atlas else 'path','5 carriers, 15 rings, missing seats, displacement and restoration OK')

bpy.ops.wm.read_factory_settings(use_empty=True)
chain='SHQGFLXD'
parts=[dict(id=i,kind=k,at=[3*j,0]) for j,(i,k) in enumerate(
       zip(chain,('laser','hwp','qwp','polarizer','filter','lens','linbo3','detector')))]
by_id={p['id']:p for p in parts}
by_id['H'].update(label='HWP θ',setting='θ')
by_id['Q'].update(label='QWP',angle=30)
d=dict(parts=parts,channels={'path':'#218DF6'},rays=[[a,'out',b,'path'] for a,b in zip(chain,chain[1:])])
plate_key={'version':1,'source':'Synthetic circular waveplates','strict':['settings'],
           'settings':{'H':{'symbol':'θ'},'Q':{'unit':'deg','values':[30]}}}
build(d,{'style':'both','materials':{'ring_hwp':'#965426'}},None,None,plate_key)

def check_plates(view):
    def verify():
        result=inspect(view,d,plate_key)
        assert result['source_checks']['status']=='PASS'
    verify()
    hwp=view.objects['Port.H']
    hwp['setting_deg']=0
    rejects(verify,'Unexpected dial value: H')
    del hwp['setting_deg']
    verify()
    # Move the physical tick only; the declared 30° and its caption stay fixed.
    dial,=(o for o in view.objects['Port.Q'].children if o.get('dial')=='Q')
    start=dial.location.copy()
    dial.location.x+=.05
    rejects(verify,'Dial orientation: Q')
    dial.location=start
    verify()
    print('CIRCULAR',view.name,'free HWP, fixed QWP, false zero, displaced dial and restoration OK')

for view in bpy.data.scenes:
    bpy.context.window.scene=view
    check_plates(view)
s=bpy.data.scenes['light']
bpy.context.window.scene=s
def alerts():
    return review(s,d)['alerts']
inspect(s,d)
assert not alerts()
ring_controls(s,alerts)
root=s.objects['Port.H']
band=next(o for o in root.children if o.get('identifier_ring'))
other=s.objects['Port.Q']['ring_finish']
sample=next(o for o in s.objects if o.get('sample_of')==band)
assert 'ring_seat' in band
band.location.x+=.82
assert 'identifier ring: H' in alerts()
band.location.x-=.82
band.scale.x=.5
assert 'identifier ring: H' in alerts()
band.scale.x=1
assert not alerts()
widened=widen_bore(root)
components=s.collection.children['02 / Components']
components.hide_viewport=True
inspect(s,d)
assert 'identifier ring: H' in alerts() and components.hide_viewport
widened.value=0
assert not alerts() and components.hide_viewport
components.hide_viewport=False
band.visible_camera=False
assert 'identifier ring: H' in alerts()
band.visible_camera=True
slot=sample.material_slots[0]
slot.link='OBJECT'
slot.material=other
assert '3D legend material: hwp' in alerts()
slot.link='DATA'
band.data.materials[0]=other
assert 'identifier ring: H' in alerts()
band.data.materials[0]=root['ring_finish']
assert not alerts()
title=next(o for o in s.objects if o.get('category')=='legend' and o.get('owner')=='linbo3')
assert title.data.body=='LiNbO₃'
title.scale.x=-1
rejects(lambda:inspect(s,d),'mirrored')
title.scale.x=1
for name,mode in [('Annotations / light','indirect_only'),('02 / Components','holdout')]:
    branch=s.view_layers[0].layer_collection.children[name]
    setattr(branch,mode,True)
    rejects(lambda:inspect(s,d),'Render layer')
    setattr(branch,mode,False)
inspect(s,d)
assert not alerts()
print('STUDIO supports, mirrored text, layer contribution and ring seats OK')
title.data.body='LINBO3'
rejects(lambda:inspect(s,d),'Caption mismatch')
del s['legend_notation']
rejects(lambda:inspect(s,d),'Inconsistent legend notation')
print('STUDIO custom ring, material override and mixed notation OK')

# Reopen the three public projects, never save injected faults.
from catalog import STANDARD
from optics import load, normalized
from semantics import read_source
examples=Path(__file__).resolve().parents[1]/'examples'
for book in ('shared','incidence','atlas'):
    file=examples/'sample'/book/('atlas.blend' if book=='atlas' else 'optics.blend')
    if book!='atlas':
        source,digest=read_source(examples/(book+'.constraints.json'))
        expected=normalized(load(examples/(book+'.json')),load(examples.parent/'profiles'/(STANDARD+'.json')))
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
    assert set(bpy.data.scenes.keys())=={'light','bench'}
    for s in bpy.data.scenes:
        bpy.context.window.scene=s
        if book=='atlas':
            assert s['atlas_standard']==STANDARD and not atlas_check()
        else:
            bundle=json.loads(s['optical_layout'])
            assert s['standard']==STANDARD and bundle['constraints_sha256']==digest
            layout=bundle['layout']
            assert layout==expected
            result=inspect(s,layout,source)
            assert result['source_checks']['status']==result['finite_mesh']==result['annotation_check']['status']=='PASS'
            assert review(s,layout)['status']=='CHECKED'
    # Both views share the same hardware.
    if book=='atlas':
        ring_controls(s,atlas_check,atlas=True)
    else:
        strips=[o for o in s.objects if o.get('plate_strip')]
        assert len(strips)==4 and len({o.parent for o in strips})==1
        strip=strips[0]
        strip.visible_camera=False
        assert 'identifier ring: '+strip.parent.name.removeprefix('Port.') in review(s,layout)['alerts']
        strip.visible_camera=True
        assert review(s,layout)['status']=='CHECKED'
    print('SAMPLE',book,'both views and restored hardware OK')

# Parallel rails with different propagation directions. Only the part list
# changes order; port order is physical input and must not be sorted.
def rail_labels(reverse):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    parts=[]
    rays=[]
    for row,sign in (('north',1),('south',-1)):
        for j,(kind,label) in enumerate(zip(('laser','hwp','lens','detector'),
                                           ('Source','HWP θ','Lens','D₁' if sign>0 else 'D₂'))):
            key=row+str(j)
            parts.append(dict(id=key,kind=kind,at=[sign*(3*j-4.5),sign*2.5],label=label))
            if j:
                rays.append([row+str(j-1),'out',key,'ref'])
    data=dict(parts=parts[::-1] if reverse else parts,rays=rays,channels={'ref':'#2288FF'})
    build(data,dict(style='light',yaw=9,elevation=44),None,None)
    scene=bpy.context.scene
    inspect(scene,data)
    words={o['owner']:o for o in scene.objects if o.get('category')=='part'}
    view=scene.camera.matrix_world.inverted()
    for i,o in words.items():
        delta=view@o.location-view@scene.objects['Port.'+i].location
        assert delta.y*(1 if i.startswith('north') else -1)>0
    return scene,data,words,{i:o.location.copy() for i,o in words.items()}

initial=rail_labels(False)[3]
s,d,words,reordered=rail_labels(True)
assert initial.keys()==reordered.keys() and all((initial[i]-p).length<.0001 for i,p in reordered.items())
print('CAPTIONS parallel rails and harmless list reversal OK')
word=words['north1']
plain=words['north2']
labels=s.collection.children['Annotations / light']
labels.hide_viewport=False
old=word.data.body,plain.data.body
word.data.body=plain.data.body='H'
bpy.context.view_layer.update()
assert plain.dimensions.y>0 and abs(word.dimensions.y/plain.dimensions.y-1)<.01
word.data.body,plain.data.body=old
labels.hide_viewport=True
print('CAPTIONS Greek and plain cap heights matched')
def check_words():
    return inspect(s,d)
word['owner']='south1'
rejects(check_words,'Caption mismatch')
word['owner']='north1'
word.data.body='HWP φ'
rejects(check_words,'Caption mismatch')
word.data.body='HWP '+chr(0x378)
rejects(check_words,'Possible missing glyph')
word.data.body='HWP θ'
word.data.offset_x=.1
rejects(check_words,'Caption ink position')
word.data.offset_x=0
check_words()
print('CAPTIONS wrong owner, symbol, missing glyph and shifted ink rejected; restored OK')
# Move only the text box, leaving the object and its recorded slot untouched.
labels.hide_viewport=False
def ink_center():
    ev=word.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return ev.matrix_world@(sum(map(Vector,ev.bound_box),Vector())/8)
box=word.data.text_boxes[0]
assert len(word.data.text_boxes)==1 and (box.x,box.y,box.width,box.height)==(0,0,0,0)
original=ink_center()
target=s.objects['Port.'+plain['owner']].matrix_world.translation.copy()
shift=word.matrix_world.to_3x3().inverted()@(target-original)
box.x,box.y=shift.xy
view=s.camera.matrix_world.inverted()
error=(view@ink_center()-view@target).xy.length*s.render.resolution_x/s.camera.data.ortho_scale
assert error<.01 and word.location==Vector(word['anchor'])
rejects(check_words,'Caption ink position')
box.x=box.y=0
assert (ink_center()-original).length<.0001
labels.hide_viewport=True
check_words()
print('CAPTIONS displaced text box rejected; target error in pixels',error)
for axis in ('x','y'):
    setattr(box,axis,1e-7)
    check_words()
    setattr(box,axis,1.1e-6)
    rejects(check_words,'Caption ink position')
    setattr(box,axis,0)
for extent in ('width','height'):
    setattr(box,extent,1e-7)
    rejects(check_words,'Caption ink position')
    setattr(box,extent,0)
check_words()
print('CAPTIONS offset tolerance, strict zero dimensions and restoration OK')
eye=s.camera.matrix_world.to_quaternion()@Z
center=word.location.copy()
bpy.ops.mesh.primitive_cube_add(size=1,location=center+eye)
cover=bpy.context.object
cover.data.materials.append(word.active_material)
rejects(check_words,'Obscured caption')
parent=bpy.data.collections.new('Extra')
child=bpy.data.collections.new('Nested')
s.collection.children.link(parent)
parent.children.link(child)
child.objects.link(cover)
s.collection.objects.unlink(cover)
child.hide_render=True
check_words()
child.hide_render=False
parent.hide_render=True
check_words()
s.collection.children.link(child)
rejects(check_words,'Obscured caption')
layer=bpy.context.view_layer.layer_collection.children[child.name]
layer.exclude=True
check_words()
layer.exclude=False
cover.hide_viewport=True
rejects(check_words,'Obscured caption')
assert cover.hide_viewport
cover.hide_viewport=False
cover.location=center-eye
check_words()
print('CAPTIONS hidden, excluded and secondary collection paths OK; real foreground rejected; rear OK')

"""Background Blender only. Reopen V2 shared, incidence and atlas; mutate memory only."""
import json
import sys
from copy import deepcopy
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector as V
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from atlas import readback
from checks import inspect
from layout import solve
from semantics import read_source
from catalog import STANDARD

shared,incidence,atlas=sys.argv[sys.argv.index('--')+1:]
detected=[]


def reject(name,reason,action):
    try:
        action()
    except ValueError as e:
        assert reason in str(e),str(e)
        detected.append(name)
        print('REJECT',name,str(e)[:110],flush=True)
    else:
        raise AssertionError('Missed: '+name)


def reopen(file):
    bpy.ops.wm.open_mainfile(filepath=str(Path(file).resolve(strict=True)),load_ui=False,use_scripts=False)
    assert set(bpy.data.scenes.keys())=={'light','bench'}


def verify():
    return inspect(s,d,key)


def change(name,obj,attr,value,reason):
    old=getattr(obj,attr)
    if attr=='default_value' and not isinstance(old,float):
        old=tuple(old)
    elif hasattr(old,'copy') and not isinstance(old,bpy.types.ID):
        old=old.copy()
    setattr(obj,attr,value)
    try:
        reject(name,reason,verify)
    finally:
        setattr(obj,attr,old)


def prop(name,obj,attr,value,reason):
    old=obj.get(attr)
    obj[attr]=value
    try:
        reject(name,reason,verify)
    finally:
        if old is None:
            del obj[attr]
        else:
            obj[attr]=old


def track_loop():
    parts=[dict(id=i,kind=k,at=[x,y]) for i,k,x,y in [
        ('A','laser',-4,-1.2),('W','hwp_array',0,0),('D','detector',4,-1.2),
        ('E','mirror',4,1.2),('N','mirror',4,5),('L','mirror',-4,5),('M','mirror',-4,1.2)]]
    parts[1].update(axis=[1,0],depth=.058,aperture=1.5,tracks={
        'a':{'from':'A.out','in':-1.2,'out':-1.2},'b':{'from':'M.R','in':1.2,'out':1.2}})
    rays=[[i,p,j,'Red'] for i,p,j in [('A','out','W'),('W','a','D'),('W','b','E'),
                                       ('E','R','N'),('N','R','L'),('L','R','M'),('M','R','W')]]
    return dict(parts=parts,rays=rays,channels={'Red':'#C42138'})


def block_controls(face):
    mesh=face.data
    original=bmesh.new()
    original.from_mesh(mesh)
    work=original.copy()
    try:
        bmesh.ops.triangulate(work,faces=list(work.faces))
        work.to_mesh(mesh)
        mesh.update()
        verify()
        print('TRIANGULATED',s.name,face.name)
        bmesh.ops.delete(work,geom=[f for f in work.faces if abs(f.normal.x)>.9],context='FACES_ONLY')
        work.to_mesh(mesh)
        mesh.update()
        assert len(mesh.vertices)==8 and len(mesh.polygons)==8
        reject('missing faces '+s.name,'Incomplete optical block',verify)
    finally:
        original.to_mesh(mesh)
        mesh.update()
        original.free()
        work.free()
    verify()


loop=track_loop()
reject('unfed loop','disconnected',lambda:solve(loop))
loop['parts'][1].update(kind='bd',depth=1.3,displacement={'a':0,'b':0,'b.1':2.4})
loop['parts'][1]['tracks']['b']['also']=[{'from':'A.out','in':-1.2}]
solve(loop)
print('ACCEPT fed feedback via common exit')

for example,file in [('shared',shared),('incidence',incidence)]:
    reopen(file)
    key,digest=read_source(ROOT/'examples'/(example+'.constraints.json'))
    for s in bpy.data.scenes:
        bpy.context.window.scene=s
        packet=json.loads(s['optical_layout'])
        assert packet['constraints_sha256']==digest and s['standard']==STANDARD
        d=packet['layout']
        result=verify()
        assert result['source_checks']['status']==result['annotation_check']['status']==result['finite_mesh']=='PASS'
        assert result['internal_segments']==(6 if example=='shared' else 4)
        print('ACCEPT',example,s.name,result['parts'],result['rays'],flush=True)
        for part in (('Plate','Join') if example=='shared' else ('Rail','Fork')):
            block_controls(next(o for o in s.objects['Port.'+part].children if o.get('face')))
    s=bpy.data.scenes['light']
    bpy.context.window.scene=s
    roots={o.name[5:]:o for o in s.objects if o.name.startswith('Port.')}
    permuted=deepcopy(d)
    permuted['parts'].reverse()
    permuted['rays'].reverse()
    inspect(s,permuted,key)
    print('REORDER',example,'OK')
    if example=='shared':
        swapped=deepcopy(d)
        for ray in swapped['rays']:
            if ray[0]=='Tap':
                ray[3]='Loss' if ray[1]=='T' else 'Readout'
        reject('display swap','channels',lambda:solve(swapped,key))
        plate=roots['Plate']
        assert not any('dial' in o for o in plate.children)
        prop('unknown as zero',plate,'setting_deg',0,'Unexpected dial')
        prop('wrong PPBS function',roots['Tap'],'function','bs','Function readback')
        prop('plate type',plate,'kind','qwp_array','Part identity')
        prop('BD second arrival',s.objects['Ray.Join.~out.1'],'arrival','Plate.u','Track arrival')
        prop('loss role',s.objects['Ray.Tap.R'],'beam_role','readout','Beam metadata')
        prop('loss parameter',roots['Tap'],'specification','{}','Specification readback')
        change('reversed BD',roots['Join'],'rotation_quaternion',(0,0,0,1),'Center/axis')
        change('scale',plate,'scale',(1,.92,1),'Scale changed')
        change('removed plate',next(o for o in plate.children if o.get('face')),'hide_render',True,'Catalog finish')
        base=next(o for o in roots['Tap'].children if o.get('foot'))
        change('stage detached',base,'location',base.location+V((0,0,-.025)),'Catalog seating')
        strip=next(o for o in plate.children if o.get('plate_strip'))
        color=strip.active_material.node_tree.nodes['Principled BSDF'].inputs['Base Color']
        change('material drift',color,'default_value',(1,0,0,1),'Catalog finish')
        optic=next(o for o in roots['Fan'].children if o.get('face'))
        mix=next(n for n in optic.active_material.node_tree.nodes if n.type=='MIX_SHADER')
        change('glass opacity',mix.inputs[0],'default_value',0,'Catalog finish')
        label=next(o for o in s.objects if o.get('category')=='part' and o.get('owner')=='Plate')
        prop('wrong adjacent owner',label,'owner','Fan','Caption mismatch')
    else:
        prop('wrong dial',roots['Rail'],'setting_deg',0,'Setting readback')
        explicit=deepcopy(d)
        next(p for p in explicit['parts'] if p['id']=='Face')['tracks']['turn']['face']=-1
        inspect(s,explicit,key)
        print('ACCEPT explicit default face')
        prop('physical cut',roots['Beyond'].children[0],'foot','cut','Materialized cut')
        change('shared PBS drift',roots['Face'],'location',roots['Face'].location+V((.05,0,0)),'Center/axis')
        for field,value in [('side',1),('face',1),('in',.8)]:
            wrong=deepcopy(d)
            next(p for p in wrong['parts'] if p['id']=='Face')['tracks']['turn'][field]=value
            reject('incidence '+field,'Outside splitter' if field=='in' else 'Port direction',lambda:solve(wrong,key))
    assert verify()['annotation_check']['status']=='PASS'
    print('RESTORED',example)

reopen(atlas)
for s in bpy.data.scenes:
    assert s['atlas_standard']==STANDARD
    result=readback(s)
    assert not result['review']
    print('ATLAS',s.name,result['specimens'],result['labels'])
print('V2 expected rejections:',len(detected))

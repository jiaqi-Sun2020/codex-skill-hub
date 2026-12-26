"""Blender background regression. Inputs are clean splitter and relay examples, not edited on disk."""
import sys
import json
from pathlib import Path
import bmesh

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from layout import solve
import bpy
from mathutils import Vector as V
from checks import inspect, interferences, glyphs
from hardware import Parts
splitter,relay=[Path(v).resolve(strict=True) for v in sys.argv[sys.argv.index('--')+1:]]


def reopen():
    bpy.ops.wm.open_mainfile(filepath=str(splitter),load_ui=False,use_scripts=False)
    global s,d,part
    s=bpy.data.scenes['light']
    d=json.loads(s['optical_layout'])['layout']
    root=s.objects['Port.L']
    part=Parts(bpy.data.collections['02 / Components'],{'x':s.objects['Ray.L.out'].active_material},root)

def reject(reason,call,*args):
    try:
        call(*args)
    except ValueError as err:
        assert reason in str(err),err
        print('REJECT',err,flush=True)
    else:
        raise AssertionError('Missed '+reason)


def routes():
    def load(name):
        return json.loads((Path(__file__).resolve().parents[1]/'examples'/name).read_text(encoding='utf8'))
    crossing=load('relay.json')
    crossing['parts'].extend([dict(id='Stray',kind='laser',at=[-8,1.1]),
                              dict(id='Screen',kind='detector',at=[8,1.1])])
    crossing['rays'].append(['Stray','out','Screen','ice'])
    reject('Unlisted relay intercept',solve,crossing)
    for p in crossing['parts'][-2:]:
        p['at'][1]=3.2
    solve(crossing)
    d=load('relay.json')
    key=load('relay.constraints.json')
    d['parts'].reverse()
    d['rays'].reverse()
    solve(d,key)
    for p in d['parts']:
        x,y=p['at']
        p.update(at=[-1.25*y,1.25*x],scale=1.25)
    shared=d['parts'][-1]
    shared['axis']=[0,1]
    solve(d,key)
    d['parts'][0]['at'][0]+=.2
    reject('Port direction',solve,d,key)
    d['parts'][0]['at'][0]-=.2
    shared['aperture']=2
    reject('Outside aperture',solve,d,key)
    shared['aperture']=3
    shared['tracks']['hi']['from']='Alpha.out'
    reject('Conflicting entrance',solve,d,key)
    d=load('splitter.json')
    d['parts'].append(dict(id='Aux',kind='laser',at=[0,-4]))
    d['rays'].append(['Aux','out','S','in'])
    rule=dict(version=1,source='Synthetic: left incidence defines transmission',reference_inputs={'S':'L.out'})
    d['parts'][1]['primary']='L.out'
    d['rays'].reverse()
    solve(d,rule)
    d['parts'][1]['primary']='Aux.out'
    reject('Wrong ports',solve,d,rule)
    d=load('splitter.json')
    d['parts']=d['parts'][:2]+[d['parts'][3]]
    d['rays']=d['rays'][:2]
    d.pop('expected')
    reject('Wrong ports',solve,d)
    d['parts'][1].update(omit='R',axis=[-1,1])
    reject('independent evidence',solve,d)
    rule=dict(version=1,source='Synthetic: reflected arm omitted',omissions={'S.R':'omitted'})
    solve(d,rule)
    d['parts'][2]['kind']='cut'
    reject('independent evidence',solve,d,rule)
    rule['omissions']['D1.end']='cut'
    solve(d,rule)
    print('ROUTES 6 accepted / 8 rejected',flush=True)


def relay_readback():
    for case in ('arrival','face','offset'):
        bpy.ops.wm.open_mainfile(filepath=str(relay),load_ui=False,use_scripts=False)
        s=bpy.data.scenes['light']
        d=json.loads(s['optical_layout'])['layout']
        ray=s.objects['Ray.Glass.~mid']
        if case=='arrival':
            ray['arrival']='Alpha.out'
            reason='Track arrival'
        elif case=='face':
            next(o for o in s.objects if o.get('face')=='Glass').scale.y*=.9
            reason='Relay aperture changed'
        else:
            ray.location.y+=.12
            reason='Off-center'
        reject(reason,inspect,s,d)


routes()
relay_readback()
reopen()
labels=bpy.data.collections['Annotations / light']
labels.hide_viewport=False
glyphs(labels)
next(o for o in labels.objects if o.type=='FONT').data.body=chr(0x378)
reject('Possible missing glyph',glyphs,labels)
for case,expect in [('inside','inside'),('scaled','inside'),('cross','surface'),('near','clear'),('bore','clear'),('surround','enclosed'),('open','uncertain'),('touch','clear')]:
    reopen()
    ray=s.objects['Ray.L.out']
    if case=='bore':o=part.drum(V((1.8,0,0)),.11,.4,'x',bore=.07,bevel=0)
    elif case=='surround':o=part.box(V((1.8,0,0)),(4,.5,.5),'x',bevel=0)
    elif case=='touch':o=part.box(V((-.05,0,0)),(.1,.12,.12),'x',bevel=0)
    else:o=part.box(V((1.8,{'cross':.043,'near':.051}.get(case,.02),0)),(.015,.01,.01),'x',bevel=0)
    if case=='open':
        bm=bmesh.new()
        bm.from_mesh(o.data)
        bm.faces.remove(next(iter(bm.faces)))
        bm.to_mesh(o.data)
        bm.free()
    if case=='scaled':
        o.scale=(1,.8,1.3)
        ray.scale.x=1.2
        o.rotation_euler.z=.57
    bpy.context.view_layer.update()
    proof={'pairs':[]}
    try:interferences([ray,o],bpy.context.evaluated_depsgraph_get(),True,proof)
    except ValueError as ex:
        if 'Blocked' not in str(ex):raise
    got=proof['pairs'][0][2] if proof['pairs'] else 'clear'
    print(case,got,expect,flush=True)
    assert got==expect
    if case not in ['surround']:
        try:result=inspect(s,d)
        except ValueError as e:assert expect in ['surface','inside'] and expect in str(e),e
        else:assert (expect=='clear' and result['finite_mesh']=='PASS') or (expect=='uncertain' and result['finite_mesh']=='UNVERIFIED'),(case,result['obstruction'])

print('VOLUME 8 as expected',flush=True)

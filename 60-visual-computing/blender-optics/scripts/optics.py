"""Run through Blender in background with --factory-startup --disable-autoexec."""
import sys
sys.dont_write_bytecode = True
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import argparse
import json
import time
import tempfile
import hashlib
import bpy
from layout import check, solve
from semantics import read_source, unique
from catalog import STANDARD, SPLITTERS
from runtime import probe, adapter, configure, GET, CREDIT, PACK


def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'),object_pairs_hook=unique) if path else {}


def write(path,obj):
    with path.open('x',encoding='utf-8') as f:
        json.dump(obj,f,ensure_ascii=False,indent=2)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def arguments():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['probe','build','verify','render','atlas'])
    p.add_argument('--layout',type=Path)
    p.add_argument('--constraints',type=Path,help='Reviewed external source, not bundled in the layout')
    p.add_argument('--file',type=Path)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--profile',type=Path)
    p.add_argument('--standard',choices=[STANDARD],help='Use the bundled v2 studio before personal overrides')
    p.add_argument('--preview',action='store_true',help='Low-sample proof for build or atlas')
    p.add_argument('--project',type=Path)
    p.add_argument('--overrides',type=Path)
    p.add_argument('--save-profile',type=Path)
    p.add_argument('--style',choices=['light','bench','both'])
    p.add_argument('--device',choices=['AUTO','CPU','OPTIX','CUDA','HIP','METAL','ONEAPI'])
    p.add_argument('--samples',type=int)
    p.add_argument('--width',type=int)
    p.add_argument('--clean',action='store_true')
    g=p.add_mutually_exclusive_group()
    g.add_argument('--pack')
    g.add_argument('--no-assets',action='store_true')
    g.add_argument('--check-downloads',action='store_true')
    return p.parse_args(sys.argv[sys.argv.index('--')+1:])


def merge(a,b):
    result=a.copy()
    for k,v in b.items():
        result[k]=merge(a.get(k,{}),v) if isinstance(v,dict) else v
    return result


def normalized(data,cfg):
    if cfg.get('standard')==STANDARD:
        data.setdefault('height',cfg['plane'])
        for p in data['parts']:
            if p['kind'] in SPLITTERS and 'tracks' not in p and sum(r[2]==p['id'] for r in data['rays'])>1:
                check('primary' in p,'Name primary input for dual incidence: '+p['id'])
        data['channels']={name:cfg['channel_defaults'][value[1:]] if value.startswith('@') else value
                          for name,value in data['channels'].items()}
    return data


def run(a,out,report):
    check(bpy.app.background and not bpy.data.filepath, 'Start in a fresh background process')
    cfg={'style':'both','device':'AUTO'}
    if a.standard:
        check(a.action in ('build','atlas','probe'),'Saved scenes retain their build standard')
        profile=HERE.parent/'profiles'/(a.standard+'.json')
        cfg=merge(cfg,load(profile))
        report['standard_sha256']=sha(profile)
    for path in (a.profile,a.project,a.overrides):
        cfg=merge(cfg,load(path))
    check(cfg.get('standard') in (None,STANDARD) and (not a.standard or cfg.get('standard')==a.standard),
          'Unknown or conflicting studio standard')
    if a.preview:
        check(a.action in ('build','atlas'),'Preview applies to new scenes only')
        cfg.update(width=1600,samples=cfg.get('preview_samples',16))
    for name in ('style','device','samples','width','pack'):
        if getattr(a,name) is not None:
            cfg[name]=getattr(a,name)
    if a.no_assets:
        cfg.pop('pack',None)
    if a.check_downloads:
        cfg['pack']=str(Path.home()/'Downloads'/PACK)
    check(cfg['style'] in ('both','light','bench'),'Unknown style')
    check(cfg.get('width',3840)>=128 and cfg.get('samples',64)>0,'Bad render settings')
    if a.action=='atlas':
        check(not (a.layout or a.file or a.constraints or a.pack or a.check_downloads or a.clean or a.save_profile),
              'Atlas is a labeled native display, not a layout, pack or optical verification')
        cfg.pop('pack',None)
        from atlas import make_atlas
        report.update(source_checks={'status':'NOT_APPLICABLE'},visual_review='UNVERIFIED',settings=cfg)
        backend=probe(out,cfg['device'],report)
        make_atlas(cfg,out,report)
        return render_views(a,out,report,cfg,backend)
    rules,stamp=read_source(a.constraints)
    report['constraints_sha256']=stamp
    report['visual_review']='UNVERIFIED'
    report['source_checks']={'status':'UNVERIFIED'}
    if rules is None and a.action!='probe':
        report['notes'].append('No external scientific constraints; source agreement unverified.')
    proto=None
    data=None
    if a.action=='build':
        data=normalized(load(a.layout),cfg)
        solve(data,rules,coverage=report['source_checks'])
        check(.001<=cfg.get('radius',.044)<.15*min(n.get('scale',1) for n in data['parts']),
              'Choose a smaller positive beam radius or increase the smallest part scale')
        if not (rules or {}).get('ports'):
            report['notes'].append('No independent port anchors; reconcile with the source manually.')
    backend=probe(out,cfg['device'],report)
    if a.action in ('build','probe'):
        wanted_pack=bool(cfg.get('pack'))
        if wanted_pack and (data is None or any(n['kind']=='mirror' for n in data['parts'])):
            pack=Path(cfg['pack']).expanduser().absolute()
            if pack.is_dir():
                pack=pack/PACK
            try:
                proto=adapter(pack,out,backend)
                cfg['pack']=str(pack)
                report['library']={'verified':'Mirror','sha256':sha(pack)}
            except Exception as e:
                report['notes'].append('Pack not used: '+str(e))
                cfg.pop('pack',None)
                bpy.ops.wm.read_factory_settings(use_empty=False)
        if not cfg.get('pack') and not a.no_assets:
            report['notes'].append(GET)
        if a.save_profile:
            check(a.action=='probe' and (proto or not wanted_pack), 'Profile requires a successful probe')
            check(a.save_profile.suffix.lower()=='.json','Expected new personal .json')
            write(a.save_profile,{**cfg,'blender':bpy.app.binary_path})
        if a.action=='probe':
            return
    if a.action=='build':
        from scene import build
        write(out/'layout.json',data)
        report['settings']=cfg
        original=bpy.context.scene
        bpy.context.window.scene=bpy.data.scenes.new('Diagram')
        bpy.data.scenes.remove(original)
        font=None
        if cfg.get('font'):
            font=bpy.data.fonts.load(str(Path(cfg['font']).absolute()))
        build(data,cfg,proto,font,rules)
        if proto and any(n['kind']=='mirror' for n in data['parts']):
            report['credit']=CREDIT
        bundle=json.dumps({'layout':data,'credit':report.get('credit'),'constraints_sha256':stamp,'schema':2,
                           'defaults':{k:cfg[k] for k in ('standard','plane','channel_defaults') if k in cfg}},
                          ensure_ascii=False)
        for s in bpy.data.scenes:
            s['optical_layout']=bundle
        file=out/'optics.blend'
        check(not file.exists(),'Scene exists')
        bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True,relative_remap=False)
    else:
        file=a.file.resolve(strict=True)
    check(file.is_file() and file.suffix.lower()=='.blend','Expected a .blend')
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
    report['reopened_sha256']=sha(file)
    check('optical_layout' in bpy.context.scene,'Expected a diagram, not a display atlas')
    bundle=json.loads(bpy.context.scene['optical_layout'],object_pairs_hook=unique)
    if 'schema' not in bundle:
        report['notes'].append('Legacy scene: partial text verification; no finite envelope proof.')
    else:
        check(bundle['schema'] in (1,2),'Unsupported scene verification schema')
    if bundle.get('credit'):
        report['credit']=bundle['credit']
    pinned=bundle.get('constraints_sha256')
    if pinned and pinned!=stamp:
        report['source_checks']={'status':'UNVERIFIED','required_sha256':pinned}
        raise ValueError('Supply the matching constraints file or rebuild against a reviewed source')
    data=bundle['layout']
    solve(data,rules,coverage=report['source_checks'])
    shared=('01 / Optical centers','02 / Components','03 / Propagation')
    for s in bpy.data.scenes:
        for name in shared:
            check(name in s.collection.children and not s.collection.children[name].hide_render,
                  'Missing shared collection: '+name)
    if a.layout:
        check(data==normalized(load(a.layout),bundle.get('defaults',{})),'Supplied source differs from scene')
    from checks import inspect
    from appearance import review
    views=report['views']={}
    for s in bpy.data.scenes:
        check(json.loads(s['optical_layout'],object_pairs_hook=unique)==bundle,'Different scene inputs')
        if 'schema' in bundle:
            check(s.get('optics_readback')==bundle['schema'],'Missing scene validation markers')
        check(s.get('standard')==bundle.get('defaults',{}).get('standard'),'Studio standard mismatch')
        views[s.name]={}
        views[s.name].update(inspect(s,data,rules,evidence=views[s.name]))
        if 'view_choice' in s:
            views[s.name]['view_choice']=json.loads(s['view_choice'])
        if views[s.name]['finite_mesh']=='UNVERIFIED':
            report['notes'].append('Finite beam or containment unverified: '+s.name)
        appearance=views[s.name]['appearance']=review(s,data)
        if appearance['status']=='REVIEW':
            report['notes'].append(s.name+' studio: '+', '.join(appearance['alerts']))
        if views[s.name]['prism_contacts_for_review']:
            report['notes'].append('Prism contacts require review: '+s.name)
    if a.action=='verify':
        return
    render_views(a,out,report,cfg,backend)


def render_views(a,out,report,cfg,backend):
    views=report['views']
    wanted=set(views)
    if a.action=='render' and a.style:
        wanted={'light','bench'} if a.style=='both' else {a.style}
    check(wanted<=set(views),'Requested view absent')
    for name in sorted(wanted,reverse=True):
        check(name in ('light','bench'),'Unknown scene name')
        s=bpy.data.scenes[name]
        bpy.context.window.scene=s
        if a.clean:
            bpy.data.collections['Annotations / '+name].hide_render=True
        if a.width:
            s.render.resolution_y=round(s.render.resolution_y*a.width/s.render.resolution_x)
            s.render.resolution_x=a.width
            # An explicit width is in output pixels, not half-size preview units.
            s.render.resolution_percentage=100
        if a.samples:
            s.cycles.samples=a.samples
        png=out/(name+('-clean' if a.clean else '')+'.png')
        for key in dict.fromkeys([backend,'CPU']):
            try:
                check(not png.exists(),'Render output occupied')
                device=configure(s,key)
                started=time.monotonic()
                s.render.filepath=str(png)
                result=bpy.ops.render.render(write_still=True,scene=name)
                check('FINISHED' in result and png.is_file(), 'No image')
                views[name].update(pixels=[s.render.resolution_x,s.render.resolution_y],
                                   samples=s.cycles.samples,seconds=round(time.monotonic()-started,2),
                                   backend=key,device=device,png=png.name,sha256=sha(png))
                break
            except Exception as e:
                if key=='CPU' or png.exists():
                    raise
                report['notes'].append(f'{name}: {key} failed: {e}; trying CPU')
        from pixel_review import sample
        preview=sample(s,png,cfg.get('pixel_review',{}))
        # Render overrides, crop and percentage can differ from the saved studio.
        views[name]['pixels']=preview['pixels']
        views[name]['pixel_review']=preview
        if a.width and preview['pixels'][0]!=a.width:
            report['notes'].append(f'{name}: delivered width differs from requested {a.width} px')
        if preview['alerts']:
            report['notes'].append('Review contrast samples: '+name)


def main():
    a=arguments()
    check(a.out.is_dir(),'Supply an existing output parent outside the skill')
    out=Path(tempfile.mkdtemp(prefix='optics-',dir=str(a.out.resolve())))
    print('OUTPUT',out,flush=True)
    report={'action':a.action,'notes':[],'status':'incomplete',
            'scripts':{p.name:sha(p) for p in HERE.glob('*.py')}}
    try:
        run(a,out,report)
        report['status']='completed'
        report['execution']='WARNING' if report['notes'] else 'PASS'
    except Exception as e:
        report['execution']='FAIL'
        report['error']=str(e)
        raise
    finally:
        write(out/'report.json',report)
        print('OPTICS',out,report['status'],report['notes'],flush=True)


if __name__=='__main__':
    main()

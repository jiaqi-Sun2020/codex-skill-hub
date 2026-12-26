"""Blender-only smoke tests and an opt-in adapter for a local mirror asset."""
import os
import sys
import platform
import shutil
from pathlib import Path
import bpy
from mathutils import Vector as V
from layout import check

CREDIT = "Optical components from Optical components pack v1 by Ryo Mizuta Graphics, rendered in Blender."
PACK = 'Optical components pack V1.blend'
GET = ('Optional: https://ryomizutagraphics.gumroad.com/l/OpticalComponentsV1 ; '
       'tutorial https://www.youtube.com/watch?v=cweOh2qmf98 . '
       'Handle checkout yourself or use --no-assets. Procedural parts available.')


def memory():
    try:
        if sys.platform == 'win32':
            import ctypes
            buf=(ctypes.c_ulonglong*8)()
            buf[0]=64
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(buf)):
                return buf[2]
        else:
            return os.sysconf('SC_AVPHYS_PAGES')*os.sysconf('SC_PAGE_SIZE')
    except (AttributeError,OSError,ValueError):
        pass
    return None


def configure(scene, backend):
    p=bpy.context.preferences.addons['cycles'].preferences
    if backend != 'CPU':
        p.compute_device_type=backend
        p.refresh_devices()
        devices=[d for d in p.devices if d.type==backend]
        check(devices,'Backend unavailable: '+backend)
        for d in p.devices:
            d.use=d==devices[0]
        name=devices[0].name
    else:
        name=platform.processor() or 'CPU'
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU' if backend=='CPU' else 'GPU'
    return name


def smoke(scene,backend,path):
    name=configure(scene,backend)
    scene.render.resolution_percentage=100
    scene.render.resolution_x=192
    scene.render.resolution_y=144
    scene.render.filepath=str(path)
    scene.cycles.samples=3
    scene.cycles.use_denoising=False
    check(not path.exists(), 'Smoke output occupied')
    result=bpy.ops.render.render(write_still=True,scene=scene.name)
    check('FINISHED' in result and path.stat().st_size>150,'Smoke render failed')
    return name


def probe(folder,mode,report):
    free=shutil.disk_usage(folder).free
    available=memory()
    info=report['runtime']=dict(os=platform.system(),arch=platform.machine(),python=sys.version.split()[0],
                                blender=bpy.app.version_string,bpy=list(bpy.app.version),disk_free=free,
                                memory_available=available,attempts=[])
    check(free>128*1024**2,'Less than 128 MiB disk free')
    if not available or available<1024**3:
        report['notes'].append('Low or unknown physical memory; check before high resolution.')
    p=bpy.context.preferences.addons['cycles'].preferences
    try:
        p.refresh_devices()
    except RuntimeError as e:
        report['notes'].append(str(e))
    info['devices']=[[d.type,d.name] for d in p.devices]
    pool=['OPTIX','CUDA','HIP','METAL','ONEAPI'] if mode=='AUTO' else [mode]
    for key in [k for k in pool if k!='CPU' and (mode!='AUTO' or any(d.type==k for d in p.devices))]+['CPU']:
        try:
            info['device']=smoke(bpy.context.scene,key,folder/('probe-'+key+'.png'))
            info['backend']=key
            return key
        except Exception as e:
            info['attempts'].append([key,str(e)])
    raise RuntimeError('No verified Cycles device: '+str(info['attempts']))


def mirror_check(obj, dg):
    evaluated=obj.evaluated_get(dg)
    mesh=evaluated.data
    faces=[p for p in mesh.polygons if mesh.materials[p.material_index]
           and mesh.materials[p.material_index].name.startswith('Mirror surface')]
    check(faces, 'Mirror material missing')
    f=max(faces,key=lambda p:p.area)
    return evaluated.matrix_world@f.center,(evaluated.matrix_world.to_3x3()@f.normal).normalized()


def adapter(path,folder,backend):
    """Append one known procedural object, never open a library's scene or run its scripts."""
    check(path.is_file() and path.suffix.lower()=='.blend','Missing local .blend')
    with bpy.data.libraries.load(str(path),link=False) as (src,dst):
        check('Mirror' in src.objects, 'Mirror not in library')
        dst.objects=['Mirror']
    mirror=dst.objects[0]
    check(mirror and mirror.type=='MESH' and not mirror.animation_data and not mirror.constraints,
          'Unrecognized mirror')
    mirror.parent=None
    mirror.location=(0,0,0)
    mirror.rotation_euler=(0,0,0)
    mirror.scale=(1,1,1)
    mod=mirror.modifiers[0]
    params={'Radius':.477,'Thickness':.11,'Translation':[0.,0.,0.],'Vertices':96}
    for slot in mod.node_group.interface.items_tree:
        if slot.name in params:
            mod[slot.identifier]=params[slot.name]
    mirror.update_tag()
    s=bpy.context.scene
    s.collection.objects.link(mirror)
    bpy.context.view_layer.update()
    center,n=mirror_check(mirror,bpy.context.evaluated_depsgraph_get())
    check((center-V((0,.055,0))).length<.0002 and n.y>.999 and abs(mirror.dimensions.x-.954)<.001,
          'Uncalibrated mirror')
    s.camera.location=(.8,2,.7)
    s.camera.rotation_euler=(-s.camera.location).to_track_quat('-Z','Y').to_euler()
    bpy.data.objects['Cube'].hide_render=True
    smoke(s,backend,folder/'asset.png')
    s.collection.objects.unlink(mirror)
    return mirror

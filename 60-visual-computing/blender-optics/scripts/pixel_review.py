"""Spot checks on the delivered PNG, never a scientific or legibility verdict."""
from array import array
from statistics import median
from math import ceil
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view


def sample(scene,path,options):
    threshold=options.get('alert_below',0)
    if type(threshold) not in (int,float) or not 0<=threshold<=1:
        raise ValueError('pixel_review.alert_below must be in [0,1]')
    image=bpy.data.images.load(str(path),check_existing=False)
    try:
        width,height=image.size
        pixels=array('f',[0])*len(image.pixels)
        image.pixels.foreach_get(pixels)
    finally:
        bpy.data.images.remove(image)
    def project(v):
        q=world_to_camera_view(scene,scene.camera,v)
        return Vector((q.x*width,q.y*height))
    def rgb(point):
        x,y=map(int,point)
        if not 0<=x<width or not 0<=y<height:
            return None
        start=4*(y*width+x)
        return pixels[start:start+3]
    metrics={}
    def record(name,values):
        metrics[name]=dict(samples=len(values),contrast=median(values) if values else None)
    for obj in scene.objects:
        if obj.get('role')=='ray':
            m=obj.matrix_world
            a,b=[project(m@Vector((0,0,obj.bound_box[k][2]))) for k in (0,6)]
            normal=Vector((b.y-a.y,a.x-b.x)).normalized()
            width_px=max(1,max(abs(normal.dot(project(m@Vector(v))-a)) for v in obj.bound_box))
            side=normal*3*width_px
            count=max(1,ceil((b-a).length/(2*width_px)))
            values=[]
            weakest=None
            for i in range(count):
                p=a.lerp(b,(i+.5)/count)
                center=rgb(p)
                around=[rgb(p-side),rgb(p+side)]
                if center and all(around):
                    value=min(max(abs(x-y) for x,y in zip(center,r)) for r in around)
                    if weakest is None or value<weakest[0]:
                        weakest=(value,[int(p.x),int(p.y)])
                    values.append(value)
            record(obj.name,values)
            metrics[obj.name].update(weakest=weakest,low=sum(v<=threshold for v in values),
                                     unsampled=count-len(values))
        if obj.get('role')=='label' and not any(c.hide_render for c in obj.users_collection):
            box=[project(obj.matrix_world@Vector(v)) for v in obj.bound_box]
            xs,ys=zip(*box)
            samples=[rgb((x,y)) for x in range(int(min(xs)),ceil(max(xs)))
                     for y in range(int(min(ys)),ceil(max(ys)))]
            colors=[c for c in samples if c]
            key=obj.name+' / '+obj['category']+':'+obj['owner']
            record(key,[max(max(ch)-min(ch) for ch in zip(*colors))] if colors else [])
            metrics[key].update(font=obj.data.font.name,samples=len(colors))
    alerts=[k for k,v in metrics.items() if v['contrast'] is None or v['contrast']<=threshold
            or v.get('low') or v.get('unsampled')]
    return dict(status='REVIEW' if alerts else 'SAMPLED',alerts=alerts,objects=metrics,
                threshold=threshold,pixels=[width,height],camera=scene.camera.name)

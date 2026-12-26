"""View choice and instanced hardware keys. No optical assumptions or source data."""
from math import sin, cos, radians
import bpy
from mathutils import Vector as V, Matrix
from hardware import X
from layout import segments, check
from catalog import NAMES


def choose_view(cfg, data, pos, model):
    """Score projected housing footprints, ray clearance, visible faces and scale."""
    roots=[model.objects['Port.'+p['id']] for p in data['parts']]
    groups=[[ob.matrix_world@V(v) for ob in root.children for v in ob.bound_box] for root in roots]
    edges=segments(data,pos)
    def score(yaw,el):
        eye=V((sin(yaw)*cos(el),-cos(yaw)*cos(el),sin(el)))
        inv=(-eye).to_track_quat('-Z','Y').inverted()
        boxes=[]
        cost=0
        spans=[]
        for root,points in zip(roots,groups):
            xs,ys,_=zip(*(inv@pt for pt in points))
            l,b,r,t=min(xs),min(ys),max(xs),max(ys)
            area=(r-l)*(t-b)
            spans.append(area**.5)
            for ll,bb,rr,tt in boxes:
                common=max(0,min(r,rr)-max(l,ll))*max(0,min(t,tt)-max(b,bb))
                cost+=9*common/min(area,(rr-ll)*(tt-bb))
            boxes.append((l,b,r,t))
            facing=eye.dot(root.matrix_world.to_quaternion()@X)
            if root['kind']=='mirror':
                cost+=max(0,.34-facing)
            elif root['kind'] in ('lens','filter','qwp','hwp','polarizer','detector','apd'):
                cost+=max(0,.32-abs(facing))
        for a,_,b,_,start,end in edges:
            u=(inv@start).xy
            delta=(inv@end).xy-u
            if delta.length_squared<1e-12:
                return float('inf')
            for part,(l,lo,r,hi) in zip(data['parts'],boxes):
                if part['id'] in (a,b):
                    continue
                # Closest point along the projected ray to the housing center.
                diff=V(((l+r)/2,(lo+hi)/2))-u
                q=u+delta*max(0,min(1,diff.dot(delta)/delta.length_squared))
                if l<q.x<r and lo<q.y<hi:
                    cost+=2
        l,b,r,t=zip(*boxes)
        w,h=max(r)-min(l),max(t)-min(b)
        fill=sum(s*s for s in spans)/(w*h)
        scale=min(spans)/max(w,h)
        # Prefer visible sides on sparse scenes, but preserve depth separation
        # in a crowded projection. A hard override limits the search above.
        compression=max(0, min(.82,.48+fill)-sin(el))
        return cost+len(roots)*(.36*sin(el)+2*compression)-3*fill-6*scale+.14*abs(yaw)
    def options(field,values):
        return [radians(cfg[field])] if field in cfg else list(map(radians,values))
    if 'preferred_view' in cfg:
        yaw,el=cfg['preferred_view']
        choices=[(a,b) for a in options('yaw',(yaw,yaw-8,yaw+8))
                 for b in options('elevation',(el,el-6,el+6))]
        base=choices[0]
        return min(choices,key=lambda p:score(*p)+5*(abs(p[0]-base[0])+abs(p[1]-base[1])))
    angles=[(a,b) for a in options('yaw',(-18,18,-32,32,-9,9))
            for b in options('elevation',(33,42,51,60))]
    return min(angles,key=lambda pair:score(*pair))


def prove_glyphs(labels,fonts):
    if not fonts:
        return []
    curve=bpy.data.curves.new('Glyph proof','FONT')
    ob=bpy.data.objects.new('Glyph proof',curve)
    labels.objects.link(ob)
    def shape(ch):
        curve.body=ch
        bpy.context.view_layer.update()
        me=ob.to_mesh()
        points={(round(v.co.x,5),round(v.co.y,5)) for v in me.vertices}
        ob.to_mesh_clear()
        if not points:
            return points
        # Some fallback glyphs draw the code point inside a common frame.
        xs,ys=zip(*points)
        limits_x,limits_y=(min(xs),max(xs)),(min(ys),max(ys))
        return sorted((x,y) for x,y in points if x in limits_x or y in limits_y)
    try:
        for font,chars in fonts.items():
            curve.font=font
            missing=shape(chr(0x10FFFF))
            for ch in sorted(chars):
                outline=shape(ch)
                # The frame can differ by a font grid step between Unicode planes.
                fallback=len(outline)==len(missing) and all(
                    max(abs(x-u),abs(y-v))<=.002 for (x,y),(u,v) in zip(outline,missing))
                check(outline and not fallback, f'Possible missing glyph: U+{ord(ch):04X}; supply a font or explicit text alternative')
    finally:
        bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.curves.remove(curve)
    return sorted(set.union(*fonts.values()))


def title_font(labels,curve,font):
    """Only generated subscripts may fall back. Keep the Unicode text intact."""
    if not font:
        return
    if any(c in '₃₄' for c in curve.body):
        chars=set(curve.body)
        try:
            prove_glyphs(labels,{font:chars})
        except ValueError:
            prove_glyphs(labels,{curve.font:chars})
            curve['legend_fallback']=True
            return
    curve.font=font


def legend_kinds(data):
    return sorted({p['kind'] for p in data['parts']})


def legend_name(kind):
    return NAMES.get(kind,kind.upper())


def miniatures(labels,model,data,rot,center,width,bottom,band,text,screen):
    """Use real shared meshes; no port IDs, measurements or extra optical nodes."""
    kinds=legend_kinds(data)
    step=min(width*.91/len(kinds),band*1.45)
    # Camera-space proxies sit beyond the key lights. Illuminate only the
    # legend, never let its reflections or light change the actual apparatus.
    origin=screen(center.x,bottom+band*.64)
    for y,z,power in ((.19,.29,4.8),(-.24,.16,2.6)):
        light=bpy.data.lights.new('Legend strip','AREA')
        light.shape='RECTANGLE'
        light.size,light.size_y=width,width*.20
        light.energy=power*width**2
        lamp=bpy.data.objects.new(light.name,light)
        labels.objects.link(lamp)
        lamp.location=origin+width*(rot@V((0,y,z)))
        lamp.rotation_euler=(origin-lamp.location).to_track_quat('-Z','Y').to_euler()
        lamp.light_linking.receiver_collection=labels
    for i,kind in enumerate(kinds):
        root=next(o for o in model.objects if o.get('kind')==kind)
        parts=[o for o in root.children if o.type=='MESH']
        aim=V((.64,-.65,.52))
        if kind in ('apd','detector','stop'):
            aim.x=-aim.x
        basis=(-aim).to_track_quat('-Z','Y').inverted().to_matrix().to_4x4()
        local=basis@root.matrix_world.inverted()
        xs,ys,_=zip(*(local@o.matrix_world@V(v) for o in parts for v in o.bound_box))
        scale=min(step*.84/(max(xs)-min(xs)),band*.63/(max(ys)-min(ys)))
        x=center.x+(i-(len(kinds)-1)/2)*step
        middle=screen(x,bottom+.63*band)
        offset=V(((min(xs)+max(xs))/2,(min(ys)+max(ys))/2,0))
        m=Matrix.LocRotScale(middle,rot,V((scale,)*3))@Matrix.Translation(-offset)@local
        for o in parts:
            ob=o.copy()
            ob.parent=None
            for key in list(ob.keys()):
                del ob[key]
            ob['role']='miniature'
            ob['sample_of']=o
            ob['kind']=kind
            ob.matrix_world=m@o.matrix_world
            ob['sample_scale']=list(ob.scale)
            ob['sample_center']=list(ob.location)
            ob.visible_shadow=ob.visible_diffuse=ob.visible_glossy=False
            labels.objects.link(ob)
        title=legend_name(kind)
        text(title,x,bottom+.18*band,min(band*.18,step*1.42/len(title)),'legend',kind)

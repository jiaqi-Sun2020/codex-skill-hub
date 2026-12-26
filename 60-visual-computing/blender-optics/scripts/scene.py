"""Shared optical assemblies and independent camera-space dressings."""
from math import atan2, ceil, radians, cos, sin
from pathlib import Path
import unicodedata
import json
import bpy
from mathutils import Vector as V, Quaternion
from hardware import Parts, material, palette, SILVER, seal
from catalog import STANDARD, runs, specification
from layout import Z, check, solve, segments
from semantics import caption
from studio import choose_view, miniatures, title_font, prove_glyphs


def collection(name, parent):
    col = bpy.data.collections.new(name)
    parent.children.link(col)
    return col


def board(parts, mid, side, bench, cfg):
    key = 'bench' if bench else 'light'
    parts.mats[key] = material(key,cfg.get('background','#283441' if bench else '#edeff3'),
                               .72 if bench else 0,.55 if bench else .73)
    if not bench:
        parts.box(mid-Z*.15,(side,side,.3),key,role='platform')
        return
    # A single editable, chamfered tapped hole tile array, not a photographic texture.
    pitch = .88
    n = ceil(side/pitch)
    verts, faces = [], []
    for layer,(radius,depth) in enumerate([(0,0),(.052,0),(.038,-.015),(.038,-.086)]):
        for j in range(16):
            x,y = cos(j*6.283185307/16),sin(j*6.283185307/16)
            r = radius or .5*pitch/max(abs(x),abs(y))
            verts.append((r*x,r*y,depth))
            if layer:
                a = (layer-1)*16+j
                b = (layer-1)*16+(j+1)%16
                faces.append((a,b,b+16,a+16))
    start = mid-V((1,1,0))*((n-1)*pitch/2)
    obj=parts.solid('Thread grid',start,verts,faces,key,role='platform')
    obj.data.materials.append(parts.mats[SILVER])
    obj.data.materials.append(parts.mats['rubber'])
    for f in obj.data.polygons:
        f.material_index = f.index//16
    for axis in range(2):
        mod=obj.modifiers.new('Rows','ARRAY')
        mod.count=n
        mod.relative_offset_displace=[int(i==axis) for i in range(3)]
    parts.box(mid-.19*Z,(side,side,.23),'rubber',role='platform')


def channel_material(role, channel, color, **options):
    mat=material(role+' '+channel,color,**options)
    if role=='Path':
        # Bright axial highlight without adding a second physical core.
        tree=mat.node_tree
        facing=tree.nodes.new('ShaderNodeLayerWeight')
        ramp=tree.nodes.new('ShaderNodeValToRGB')
        base=tuple(mat.diffuse_color)
        ramp.color_ramp.elements[0].color=tuple(.73*c+.27 for c in base[:3])+(1,)
        ramp.color_ramp.elements[1].color=base
        ramp.color_ramp.elements[1].position=.15
        tree.links.new(facing.outputs['Facing'],ramp.inputs[0])
        tree.links.new(ramp.outputs[0],tree.nodes['Principled BSDF'].inputs['Emission Color'])
    # Declare identity at creation, not from the slot that happened to be assigned.
    mat['channel'],mat['display_role']=channel,role
    return mat


def beam(parts, a, b, channel, radius, arrow, segment, halo=2.15):
    delta=b-a
    direction=delta.normalized()
    obj=parts.drum((a+b)/2,radius,delta.length,('Path',channel),direction,bevel=0,n=24,role='ray')
    glow=parts.drum((a+b)/2,halo*radius,delta.length,('Glow',channel),direction,
                    bevel=0,n=24,role='glow')
    pieces=[obj,glow]
    obj['has_arrow']=bool(arrow and delta.length>2.2)
    if obj['has_arrow']:
        base=radius*2.6
        pieces.append(parts.drum(a+delta*.55,base,.19,('Path',channel),direction,
                                 tip=min(.003,base/2),bevel=0,role='arrow'))
    for piece in pieces:
        piece['segment']=segment
        piece['channel']=channel
        piece['display_material']=piece.active_material
    return obj


def illuminate(s, group, mid, scale, dark):
    s.world = bpy.data.worlds.new('Studio '+s.name)
    s.world.use_nodes=True
    s.world.node_tree.nodes.get('Background').inputs[1].default_value=.45 if dark else .54
    for i,(side,depth,z,power,color) in enumerate([
        (-.49,-.38,.74,7.7,(1,.93,.84)),(.47,.46,.53,9.8,(.73,.85,1)),
        (.39,-.52,.32,3.6,(.85,.92,1)),(-.2,.37,.43,3.6,(.79,.9,1))]):
        light=bpy.data.lights.new('Softbox','AREA')
        light.shape='RECTANGLE'
        light.size, light.size_y = scale*(.36 if not i else .58), scale*(.26 if not i else .095)
        light.energy=power*scale**2*(.77 if dark else 1.)
        light.color=color
        o=bpy.data.objects.new(light.name,light)
        group.objects.link(o)
        o.location=mid+scale*V((side,depth,z))
        o.rotation_euler=(mid-o.location).to_track_quat('-Z','Y').to_euler()


def overlaps(a,b,pad=0):
    return all(a[i]<b[i+2]+pad and b[i]<a[i+2]+pad for i in (0,1))


def greek_face(labels,curve):
    """Prefer proportional math outlines: variable fonts can fill Greek counters."""
    folder=Path(bpy.utils.system_resource('DATAFILES'))/'fonts'
    chars={c for c in curve.body if not c.isspace()}
    for filename in ('NotoSansMath-Regular.woff2','DejaVuSansMono.woff2'):
        path=folder/filename
        if not path.is_file():
            continue
        face=bpy.data.fonts.load(str(path),check_existing=True)
        try:
            prove_glyphs(labels,{face:chars})
        except ValueError:
            continue
        # Match the default cap height, not the bounding box of a subscript.
        probe=bpy.data.curves.new('Cap height','FONT')
        probe.body='H'
        obj=bpy.data.objects.new('Cap height',probe)
        labels.objects.link(obj)
        try:
            bpy.context.view_layer.update()
            target=obj.dimensions.y
            probe.font=face
            bpy.context.view_layer.update()
            curve.size*=target/obj.dimensions.y
            curve.font=face
        finally:
            bpy.data.objects.remove(obj,do_unlink=True)
            bpy.data.curves.remove(probe)
        return
    raise ValueError('No verified Greek face for '+curve.body+'; supply a suitable font')


def diagram(s, data, mid, pos, model, cfg, dark, font):
    group=collection('Studio / '+s.name,s.collection)
    cam=bpy.data.objects.new('View / '+s.name,bpy.data.cameras.new(s.name))
    group.objects.link(cam)
    s.camera=cam
    cam.data.type='ORTHO'
    yaw,el=choose_view(cfg,data,pos,model)
    if 'preferred_view' in cfg:
        from math import degrees
        actual=[round(degrees(t),4) for t in (yaw,el)]
        s['view_choice']=json.dumps(dict(reference=cfg['preferred_view'],actual=actual,
            delta=[a-b for a,b in zip(actual,cfg['preferred_view'])]))
    check(.35<el<1.57, 'Elevation out of range (21..89 degrees)')
    view=V((sin(yaw)*cos(el),-cos(yaw)*cos(el),sin(el)))
    rot=(-view).to_track_quat('-Z','Y')
    cam.rotation_euler=rot.to_euler()
    inv=rot.inverted()
    def rect(points):
        return tuple(f(p[j] for p in points) for f in (min,max) for j in (0,1))
    housings={root.name[5:]:rect([inv@(ob.matrix_world@V(corner))
                                 for ob in root.children for corner in ob.bound_box]) for root in model.objects}
    blocks=list(housings.values())
    # The source's group outlines can extend beyond the outermost housing.
    corners=[inv@V((x,y,mid.z*.65)) for zone in data.get('zones',[])
             for x in zone['bounds'][::2] for y in zone['bounds'][1::2]]
    x0,y0,x1,y1=rect([(r[0],r[1]) for r in blocks]+[(r[2],r[3]) for r in blocks]+corners)
    span=max(x1-x0,y1-y0)
    w,h=x1-x0+span*.17,y1-y0+span*.235
    legend=cfg.get('component_legend',True)
    band=min(.115*w,.125*h) if legend else 0
    h+=band
    pixels=cfg.get('width',3840)
    ratio=cfg.get('ratio',max(.78,min(1.86,w/h)))
    py=cfg.get('height',round(pixels/ratio))
    ratio=pixels/py
    width=max(w,h*ratio)
    height=width/ratio
    s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=pixels,py,100
    cam.data.ortho_scale=max(width,height)
    center=V(((x0+x1)/2,(y0+y1)/2-span*.037-band/2,(inv@mid).z))
    cam.location=rot@center+view*(span*4)
    cam.data.clip_end=span*12
    floor=V((mid.x,mid.y,0))
    board(Parts(group,palette(cfg)),floor,2.4*max(width,height)/sin(el),dark,cfg)
    illuminate(s,group,mid,span,dark)
    labels=collection('Annotations / '+s.name,s.collection)
    tint='#f6fbff' if dark else '#152435'
    ink=material('Ink',tint,glow=2.4 if dark else .65)
    mats={'ink':ink}
    overlay=Parts(labels,mats)
    size=width*cfg.get('text_scale',.020 if len(pos)>10 else .026)
    check(size>0,'Expected positive text scale')
    def screen(x,y):
        return rot@V((x,y,center.z+span*1.5))
    occupied=[]
    def text_obj(label,x,y,scale,category,owner):
        curve=bpy.data.curves.new('Legend','FONT')
        curve.body=label
        curve.align_x='CENTER'
        curve.align_y='CENTER'
        curve.size=scale
        if category=='legend':
            title_font(labels,curve,font)
        elif font:
            curve.font=font
        elif any(unicodedata.name(c,'').startswith('GREEK ') for c in label):
            greek_face(labels,curve)
        curve.materials.append(ink)
        ob=overlay.place(bpy.data.objects.new('Text / '+label,curve),screen(x,y),rot,'label')
        ob['category'],ob['owner']=category,owner
        ob['anchor']=list(ob.location)
        ob.visible_shadow=False
        ob.visible_glossy=False
        ob.visible_diffuse=False
        return ob
    # Camera-parallel text: local evaluated bounds are already in screen units.
    def measure(ob):
        ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        l,b,r,t=rect(ev.bound_box)
        check(r>l and t>b,'Empty caption: '+ob.name)
        return (r-l)/2,(t-b)/2,(r+l)/2,(t+b)/2

    def place(ob,x,y):
        _,_,ox,oy=measure(ob)
        ob.location=screen(x-ox,y-oy)
        ob['anchor']=list(ob.location)

    # Retain the direction at both ends, without sorting any physical ports.
    links={i:[] for i in pos}
    for i,_,k,_,a,b in segments(data,pos):
        v=(inv@(b-a)).xy
        if i!=k:
            links[i].append((k,v.normalized()))
            links[k].append((i,-v.normalized()))
        steps=max(30,ceil(v.length/max(.1,.2*size)))
        for j in range(1,steps):
            p=inv@a.lerp(b,j/steps)
            blocks.append((p.x-.06,p.y-.06,p.x+.06,p.y+.06))
    bottom=center.y-height/2
    s['studio_legend']=bool(legend)
    if legend:
        s['legend_notation']=1
        miniatures(labels,model,data,rot,center,width,bottom,band,text_obj,screen)
        s['studio_pieces']=sum(o.get('role')=='miniature' for o in labels.objects)
        bottom+=band
        height-=band
    keys={c:text_obj(c,0,0,size*.94,'channel',c) for c in data['channels']}
    parts={n['id']:text_obj(caption(n),0,0,size,'part',n['id']) for n in data['parts'] if caption(n)}
    zones=[text_obj(z['label'],0,0,size*1.08,'zone',z['label']) for z in data.get('zones',[])]
    bpy.context.view_layer.update()
    lengths={c:2*measure(o)[0]+3.4*size for c,o in keys.items()}
    x=center.x-sum(lengths.values())/2
    for channel,col in data['channels'].items():
        y=bottom+size*1.16
        mats['Key',channel]=channel_material('Key',channel,col,glow=1)
        key=overlay.box(screen(x+size*.82,y),(size*1.59,.163*size,.008),('Key',channel),.002,rot,role='swatch')
        key.visible_shadow=False
        key['channel']=channel
        key['display_material']=key.active_material
        key['category'],key['owner'],key['anchor']='swatch',channel,list(key.location)
        place(keys[channel],x+size*2.25+measure(keys[channel])[0],y)
        x+=lengths[channel]
    points={i:V(((a+c)/2,(b+d)/2)) for i,(a,b,c,d) in housings.items()}
    sides={}
    review=[]
    # Long labels have fewer slots. Spatial ties are independent of input order.
    for i in sorted(parts,key=lambda i:(-measure(parts[i])[0],*points[i])):
        ob=parts[i]
        a,b,c,d=housings[i]
        dx,dy,_,_=measure(ob)
        cx,cy=points[i]
        opts=[]
        for sx,sy in ((0,1),(0,-1),(1,0),(-1,0),(1,1),(-1,1),(1,-1),(-1,-1)):
            side=V((sx,sy)).normalized()
            # Prefer the outward normal of a run, or the outside of a bend.
            cost=sum(max(0,side.dot(v)) for _,v in links[i])
            if len(links[i])==1:  # Prefer continuing the row to extending the beam.
                cost=abs(side.dot(links[i][0][1]))
            cost+=.55*sum(1 for k,v in links[i] if k in sides and sides[k].dot(side)<-.9
                          and abs(side.dot(v))<.5)
            if sx*(cx-center.x)+sy*(cy-(y0+y1)/2)<0:
                cost+=.85
            for dist in (.30,.8,1.45,2.2,3.1):
                x=(c if sx>0 else a)+sx*(dx+dist*size) if sx else cx
                y=(d if sy>0 else b)+sy*(dy+dist*size) if sy else (inv@pos[i]).y
                r=x-dx,y-dy,x+dx,y+dy
                if abs(x-center.x)+dx>width*.488 or y-dy<bottom+size*2 or y+dy>bottom+height*.99:
                    continue
                if any(overlaps(r,prev,max(.045,.16*size)) for prev in occupied+blocks):
                    continue
                reach=(V((x,y))-points[i]).length
                near=min(((V((x,y))-p).length for k,p in points.items() if k!=i),default=float('inf'))
                penalty=max(0,reach+size-near)/size
                opts.append((cost+reach/size*.35+dist+3*penalty,x,y,r,side))
        check(opts,'No label space: '+ob.data.body+'; shorten labels, spread parts or decrease text_scale')
        _,x,y,r,sides[i]=min(opts,key=lambda opt:opt[0])
        if any(k in sides and sides[k].dot(sides[i])<-.9 and abs(sides[i].dot(v))<.5
               for k,v in links[i]):
            review.append('Side change along path: '+i)
        if any(overlaps(r,q,.32*size) for q in occupied):
            review.append('Tight caption spacing: '+i)
        occupied.append(r)
        place(ob,x,y)
    if review:
        s['placement_review']=review
    for zone,ob in zip(data.get('zones',[]),zones):
        left,low,right,high=zone['bounds']
        corners=[inv@V((x,y,mid.z*.65)) for x,y in ((left,low),(right,low),(right,high),(left,high))]
        name=zone['label']
        dx,dy,_,_=measure(ob)
        # Annotate a free corner; omit nothing silently if the group is cramped.
        for j,p in enumerate(corners):
            x=p.x+(dx+.72*size)*(1 if j in (0,3) else -1)
            y=p.y+size*(1.1 if j<2 else -1.1)
            r=x-dx,y-dy,x+dx,y+dy
            if y>bottom+size*2.4 and not any(overlaps(r,q,.06) for q in occupied+blocks):
                place(ob,x,y)
                occupied.append(r)
                break
        else:
            raise ValueError('No free corner for zone: '+name)
        for a,b in zip(corners,corners[1:]+corners[:1]):
            delta=b-a
            segs=max(1,ceil(delta.xy.length/(size*.55)))
            for j in range(segs):
                p=a.lerp(b,(j+.5)/segs)
                if any(overlaps((p.x,p.y,p.x,p.y),r,size*.26) for r in occupied+blocks):
                    continue
                dash=overlay.box(screen(p.x,p.y),(delta.xy.length/segs*.51,size*.054,.002),
                                 'ink',0,Quaternion(Z,atan2(delta.y,delta.x)),role='divider')
                dash.visible_shadow=False
    # A separate scene-level manifest binds each caption owner to its build-time slot.
    s['label_index']=json.dumps([[o['category'],o['owner'],list(o['anchor'])]
                                 for o in labels.objects if o.get('role') in ('label','swatch')])
    labels.hide_viewport=True
    return labels


def studio_view(first, name, cfg):
    s=first if first else bpy.data.scenes.new(name)
    s.name=name
    s.use_fake_user=True
    s.render.engine='CYCLES'
    s.render.filepath='//'+name+'-manual.png'
    s.render.image_settings.file_format='PNG'
    s.cycles.max_bounces=7
    s.cycles.transparent_max_bounces=16
    s.cycles.use_denoising=True
    s.cycles.samples=cfg.get('samples',64)
    s.view_settings.view_transform='AgX'
    s.view_settings.look='AgX - Medium High Contrast'
    return s


def build(data,cfg,proto,font,constraints=None):
    pos,axes,ports=solve(data,constraints)
    first=bpy.context.scene
    model=collection('01 / Optical centers',first.collection)
    geometry=collection('02 / Components',first.collection)
    rays=collection('03 / Propagation',first.collection)
    mats=palette(cfg)
    assemblies={}
    for n in data['parts']:
        i=n['id']
        root=bpy.data.objects.new('Port.'+i,None)
        model.objects.link(root)
        root.empty_display_size=.2
        root.location=pos[i]
        if n['kind']=='prism' and 'body' in n:
            name=n['body']
            if name not in assemblies:
                carrier=bpy.data.objects.new('Assembly.'+name,None)
                carrier['body']=name
                geometry.objects.link(carrier)
                assemblies[name]=carrier
            root.parent=assemblies[name]
        root.rotation_mode='QUATERNION'
        root.rotation_quaternion=Quaternion(Z,atan2(axes[i].y,axes[i].x))
        root.scale=(n.get('scale',1),)*3
        root['kind']=n['kind']
        root['function']=n.get('function',n['kind'])
        root['specification']=json.dumps(specification(n),sort_keys=True)
        root['axis']=list(axes[i])
        if 'setting' in n:
            root['setting_symbol']=n['setting']
        if 'angle' in n:
            root['setting_deg']=n['angle']
        Parts(geometry,mats,root).port(n,pos[i].z/root.scale.x,proto)
    if cfg.get('standard')==STANDARD:
        bpy.context.view_layer.update()
        for root in model.objects:
            if not (proto and root['kind']=='mirror'):
                seal(root)
    colors={**data['channels'],**cfg.get('colors',{})}
    for key in data['channels']:
        mats['Path',key]=channel_material('Path',key,colors[key],glow=cfg.get('power',2.25))
        mats['Glow',key]=channel_material('Glow',key,colors[key],glow=1.2,glass=.83)
    radius=cfg.get('radius',.044)
    for a,k,b,c,start,end in segments(data,pos,radius):
        ray=beam(Parts(rays,mats),start,end,c,radius,cfg.get('arrows',True) and not k.startswith('~'),a+'.'+k,cfg.get('halo',2.15))
        ray.name='Ray.'+a+'.'+k
        if k.startswith('~'):
            part=next(p for p in data['parts'] if p['id']==a)
            ray['arrival']=next(t for name,_,t in runs(part) if name==k[1:])['from']
        ray['to']=b
        for field,val in data.get('beam_info',{}).get(a+'.'+k,{}).items():
            ray['beam_'+field]=val
    bpy.context.view_layer.update()
    mid=sum(pos.values(),V((0,0,0)))/len(pos)
    views=['light','bench'] if cfg['style']=='both' else [cfg['style']]
    for j,name in enumerate(views):
        s=studio_view(None if j else first,name,cfg)
        s['optics_readback']=2
        if cfg.get('standard'):
            s['standard']=cfg['standard']
        s['arrow_bindings']=True
        if j:
            for col in [model,geometry,rays]:
                s.collection.children.link(col)
        # Font evaluation must use the view layer that owns this style's labels.
        bpy.context.window.scene=s
        try:
            view_cfg={**cfg,**cfg.get(name,{})}
            if j and cfg.get('standard')==STANDARD and not {'height','ratio','width'}.intersection(cfg.get(name,{})):
                # Fit the second projection to the same canvas; don't demote one view.
                view_cfg['height']=first.render.resolution_y
                view_cfg['width']=first.render.resolution_x
            diagram(s,{**data,'channels':{k:colors[k] for k in data['channels']}},mid,pos,model,
                    view_cfg,name=='bench',font)
        finally:
            bpy.context.window.scene=first
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.overlay.show_overlays=False
                space.shading.color_type='MATERIAL'
                space.region_3d.view_location=mid
                space.region_3d.view_distance=first.camera.data.ortho_scale
                space.region_3d.view_rotation=first.camera.rotation_euler.to_quaternion()

"""Read-only visual risk indicators for the generated studio, not optical validation."""
from collections import namedtuple
from math import degrees, asin
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector as V
from layout import Z
from studio import legend_kinds
from checks import rings_intact, used_materials
from volume import convex_core


_Drum=namedtuple('_Drum','center axis length diameter points walls')


def _drum(obj,dg):
    """Measure only evaluated native convex drums, not arbitrary remeshing."""
    if dg is None:
        return None
    ev=obj.evaluated_get(dg)
    if not ev.is_evaluated or ev.type!='MESH':
        return None
    mesh=ev.data
    caps=[p for p in mesh.polygons if len(p.vertices)>4]
    if len(caps)!=2:
        return None
    n=len(caps[0].vertices)
    if (len(caps[1].vertices)!=n or len(mesh.vertices)!=2*n or len(mesh.polygons)!=n+2
            or len(set(caps[0].vertices).union(caps[1].vertices))!=2*n):
        return None
    rims=[set(p.edge_keys) for p in caps]
    # World units relative to the midpoint, independent of object origin/axes.
    basis=ev.matrix_world.to_3x3()
    mid=(caps[0].center+caps[1].center)*.5
    span=basis@(caps[1].center-caps[0].center)
    points=[basis@(v.co-mid) for v in mesh.vertices]
    solid=convex_core(ev,points)
    if not solid or not span.length:
        return None
    axis=span.normalized()
    offsets=[basis@(mesh.vertices[i].co-p.center) for p in caps for i in p.vertices]
    # Native drums have perpendicular ends and walls parallel to the axis.
    # A taper may enclose the core but is not a supported cylindrical profile.
    if any(abs(v.dot(axis))>1e-4 for v in offsets):
        return None
    walls=[]
    for face,plane in zip(mesh.polygons,solid[1]):
        if len(face.vertices)>4:
            continue
        if (len(face.vertices)!=4 or abs(plane[1].dot(span))>1e-4 or
                any(len(r.intersection(face.edge_keys))!=1 for r in rims)):
            return None
        walls.append(plane)
    diameter=2*max(v.length for v in offsets)
    return _Drum(ev.matrix_world@mid,axis,span.length,diameter,points,walls)


def _covers_core(halo,core):
    """Lateral containment at both ends; cap spacing is checked separately."""
    offset=core.center-halo.center
    return all(normal.dot(v+offset-p)<=1e-4 for p,normal in halo.walls for v in core.points)


def review(scene, layout):
    if 'studio_legend' not in scene:
        return {'status':'UNVERIFIED','reason':'Legacy studio; open the final images.'}
    # Newly reopened, viewport-hidden icons have unevaluated matrices.
    labels=scene.collection.children['Annotations / '+scene.name]
    hidden=labels.hide_viewport
    try:
        labels.hide_viewport=False
        return _review(scene,layout)
    finally:
        labels.hide_viewport=hidden


def _review(scene, layout):
    # Reopened non-active views can still carry an unevaluated identity camera.
    for layer in scene.view_layers:
        layer.update()
    # Follow the complete layer selected by inspect, even if it isn't the first.
    layer=bpy.context.view_layer
    if bpy.context.scene!=scene or not layer.use:
        layer=next((v for v in scene.view_layers if v.use),None)
    dg=layer.depsgraph if layer else None
    alerts=set()
    def flag(condition,reason):
        if condition:
            alerts.add(reason)
    def shader(o):
        if o.type!='MESH' or not o.data.polygons or not o.material_slots:
            return None
        m=o.material_slots[o.data.polygons[0].material_index].material
        if not m or not m.use_nodes:
            return None
        output=next((n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output),None)
        if not output or not output.inputs[0].is_linked:
            return None
        node=output.inputs[0].links[0].from_node
        if node.type=='MIX_SHADER' and node.inputs[1].is_linked:
            node=node.inputs[1].links[0].from_node
        return node if node.type=='BSDF_PRINCIPLED' else None
    def transparent(o):
        shader_node=shader(o)
        if not shader_node:
            return False
        tree=shader_node.id_data
        output=next((x for x in tree.nodes if x.type=='OUTPUT_MATERIAL' and x.is_active_output),None)
        if not output or not output.inputs[0].is_linked:
            return False
        mix=output.inputs[0].links[0].from_node
        return (mix.type=='MIX_SHADER' and not mix.inputs[0].is_linked and
                0<mix.inputs[0].default_value<1 and mix.inputs[2].is_linked and
                mix.inputs[2].links[0].from_node.type=='BSDF_TRANSPARENT' and
                mix.inputs[1].is_linked and mix.inputs[1].links[0].from_node==shader_node)
    objects=scene.objects
    camera=scene.camera
    r=scene.render
    if r.use_border:
        # A region is a valid detail view, not evidence of a complete diagram.
        def outside(point):
            v=world_to_camera_view(scene,camera,point)
            return not (r.border_min_x<=v.x<=r.border_max_x and
                        r.border_min_y<=v.y<=r.border_max_y)
        for o in objects:
            mounted=o.get('role')=='hardware' and o.parent and o.parent.name.startswith('Port.')
            if o.type not in ('MESH','FONT') or not (o.get('role') in
                    ('optic','label','swatch','miniature','arrow','ray') or 'face' in o or mounted):
                continue
            if not any(outside(o.matrix_world@V(p)) for p in o.bound_box):
                continue
            if mounted:
                ev=o.evaluated_get(scene.view_layers[0].depsgraph)
                if not any(outside(ev.matrix_world@v.co) for v in ev.data.vertices):
                    continue
            alerts.add('render border: partial diagram')
            break
    eye=camera.matrix_world.to_quaternion()@Z
    elevation=degrees(asin(min(1,abs(eye.z))))
    flag(elevation>72,'flat view')
    flag(scene.view_settings.exposure>2,'exposure')
    flag(scene.render.use_simplify,'render simplification')
    plate_sizes=[]
    def effective(view):
        r=view.render
        return tuple(v*r.resolution_percentage//100 for v in (r.resolution_x,r.resolution_y))
    pixels=max(effective(scene))
    for p in layout['parts']:
        root=objects['Port.'+p['id']]
        if p['kind']=='cut':
            continue  # Graphic terminator, not mounted hardware.
        flag(not rings_intact(root,dg),'identifier ring: '+p['id'])
        for tag in ('foot','post'):
            mount=[o for o in root.children if o.get(tag)==p['kind']]
            if len(mount)!=1 or not mount[0].visible_camera or mount[0].hide_render:
                alerts.add('mount: '+p['id'])
                continue
            obj=mount[0]
            if tag=='foot':
                floor=min((obj.matrix_world@V(pt)).z for pt in obj.bound_box)
                flag(not obj.visible_shadow or abs(floor)>1e-4,'contact: '+p['id'])
                plate_sizes.append(obj.dimensions.x*pixels/camera.data.ortho_scale)
            else:
                # Center alone misses a shortened shaft floating above the collar.
                middle=sum(map(V,obj.bound_box),V())/8
                target=V(obj.get('mount_center',obj.location))
                flag((obj.matrix_local@middle-target).length>1e-4,'mount: '+p['id'])
                z=.3+(.36 if p.get('stage') else 0)
                flag(abs(min((obj.matrix_world@V(v)).z for v in obj.bound_box)-z*root.scale.z)>1e-4,
                     'mount: '+p['id'])
        # Check what each generated surface was meant to be, not the name
        # of its current material. Opaque stops, rubber and LEDs are valid.
        for o in root.children:
            family=o.get('surface_family')
            if family=='glass':
                flag(not transparent(o),'glass: '+p['id'])
            elif family=='metal':
                node=shader(o)
                flag(not node or node.inputs['Metallic'].default_value<.45,'metal: '+p['id'])
    lights=[o for o in objects if o.type=='LIGHT' and not o.light_linking.receiver_collection]
    flag(not any(o.data.use_shadow and o.data.energy>0 and not o.hide_render for o in lights),'contact lighting')
    cores={o:_drum(o,dg) for o in objects if o.get('role')=='ray'}
    unmatched=list(cores)
    max_diameter=.33*min(p.get('scale',1) for p in layout['parts'] if p['kind']!='cut')
    for o in objects:
        if o.get('role')=='ray':
            node=shader(o)
            flag(not node or not node.inputs['Emission Color'].is_linked or
                 node.inputs['Emission Strength'].default_value<=0 or
                 not cores[o] or cores[o].diameter>max_diameter,'beam profile')
        if o.get('role')=='glow':
            node=shader(o)
            halo=_drum(o,dg)
            match=next((r for r in unmatched if halo and cores[r] and
                        (halo.center-cores[r].center).length<1e-4 and
                        o.get('segment')==r.get('segment') and o.get('channel')==r.get('channel')),None)
            if match is None:
                alerts.add('halo')
                continue
            unmatched.remove(match)
            core=cores[match]
            # Equivalent to |dot| >= 1-1e-6, without rounding tiny tilts to zero.
            tilt=min((halo.axis-core.axis).length_squared,(halo.axis+core.axis).length_squared)
            flag(o.hide_render or not o.visible_camera or not transparent(o) or
                 node.inputs['Emission Strength'].default_value>4 or
                 tilt>2e-6 or not _covers_core(halo,core) or
                 abs(halo.length-core.length)>1e-4 or
                 halo.diameter>3*core.diameter,'halo')
    flag(bool(unmatched),'halo')
    if scene['studio_legend']:
        icons=[o for o in objects if o.get('role')=='miniature']
        flag({o.get('kind') for o in icons}!=set(legend_kinds(layout)) or
             len(icons)!=scene.get('studio_pieces') or
             any(not o.get('sample_of') or o.data!=o['sample_of'].data or
                 not o.visible_camera or o.hide_render or 'sample_scale' not in o or
                 any(abs(x-y)>1e-5 for x,y in zip(o.scale,o['sample_scale'])) for o in icons),'3D legend')
        # A mesh link alone does not bind a miniature to its printed caption.
        slots={o['owner']:world_to_camera_view(scene,camera,o.matrix_world.translation)
               for o in objects if o.get('category')=='legend'}
        rotations={}
        for icon in icons:
            src=icon.get('sample_of')
            kind=icon.get('kind')
            if not src or not src.parent or src.parent.get('kind')!=kind or kind not in slots:
                alerts.add('3D legend')
                break
            # Mesh sharing alone permits per-object material overrides.
            if any(slot.link=='OBJECT' for ob in (src,icon) for slot in ob.material_slots):
                flag(used_materials(icon,dg)!=used_materials(src,dg),'3D legend material: '+kind)
            if 'sample_center' in icon:
                flag((icon.matrix_world.translation-V(icon['sample_center'])).length>1e-4,'3D legend')
            # The whole miniature may rotate; each piece must share the same
            # rigid rotation relative to its source (q and -q are equivalent).
            q=icon.matrix_world.to_quaternion()@src.matrix_world.to_quaternion().inverted()
            flag(abs(rotations.setdefault(kind,q).dot(q))<1-1e-5,'3D legend')
            center=icon.matrix_world@(sum(map(V,icon.bound_box),V())/8)
            pt=world_to_camera_view(scene,camera,center)
            flag(not (0<pt.x<1 and slots[kind].y<pt.y<1 and pt.z>0)
                 or min(slots,key=lambda k:abs(pt.x-slots[k].x))!=kind,'3D legend')
    peers=[s for s in bpy.data.scenes if 'studio_legend' in s and s!=scene]
    for peer in peers:
        flag(scene.cycles.samples<peer.cycles.samples or
             any(a<b for a,b in zip(effective(scene),effective(peer))),'lower quality than companion')
    return dict(status='REVIEW' if alerts else 'CHECKED',alerts=sorted(alerts),
                elevation=round(elevation,2),min_base_px=round(min(plate_sizes,default=0),1),
                component_legend=bool(scene['studio_legend']),pixels=effective(scene),pixel_review='manual')

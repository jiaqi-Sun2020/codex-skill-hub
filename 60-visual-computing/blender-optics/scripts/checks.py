"""Read back actual scene transforms and mesh intersections, not just part counts."""
import json
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from layout import check, solve, same, Z, segments
from math import radians, sin, cos, isclose
from collections import Counter
from contextlib import contextmanager
from semantics import caption, instance
from hardware import X, finish_signature
from catalog import PLATES, SPLITTERS, BLOCKS, runs, specification, STANDARD
from runtime import mirror_check
from scene import overlaps
from studio import prove_glyphs
from volume import EPS, classify, convex_core


def interferences(objects,dg,finite,proof=None):
    # Broad phase before mesh intersection. A pair of mated prism halves
    # may share a face; report those contacts separately for human review.
    if proof is None:
        proof={'pairs':[]}
    boxes=[]
    trees={}
    cores={}
    points={}
    def vertices(ob):
        if ob not in points:
            points[ob]=[ob.matrix_world@v.co for v in ob.data.vertices]
        return points[ob]
    contacts=set()
    def tree(ob):
        if ob not in trees:
            trees[ob]=BVHTree.FromPolygons(vertices(ob),
                                            [p.vertices[:] for p in ob.data.polygons])
        return trees[ob]
    for obj in objects:
        ray=finite and obj.get('role')=='ray'
        if obj.type!='MESH' or not (ray or (obj.parent and obj.parent.name.startswith('Port.'))):
            continue
        ev=obj.evaluated_get(dg)
        if ray:
            cores[ev]=convex_core(ev,vertices(ev))
            if not cores[ev]:
                proof.setdefault('unknown_solids',[]).append(ev.name)
        corners=[ev.matrix_world@V(p) for p in ev.bound_box]
        bounds=[(min(p[i] for p in corners),max(p[i] for p in corners)) for i in range(3)]
        for other,other_bounds in boxes:
            if other.parent==ev.parent or any(a>=d-EPS or c>=b-EPS
                    for (a,b),(c,d) in zip(bounds,other_bounds)):
                continue
            if ray or other.get('role')=='ray':
                hardware=other if ray else ev
                if hardware.get('role')=='hardware':
                    beam=ev if ray else other
                    verdict=classify(cores[beam],hardware,vertices(hardware),
                                     lambda:tree(ev).overlap(tree(other)))
                    proof['pairs'].append([beam.name,hardware.name,verdict])
                    if verdict=='uncertain':
                        proof['containment']='UNVERIFIED'
                    if verdict in ('surface','inside','enclosed'):
                        proof['surface' if verdict=='surface' else 'containment']='FAIL'
                        raise ValueError(f'Blocked finite beam ({verdict}): {beam.name} / {hardware.name}')
                continue
            if tree(ev).overlap(tree(other)):
                pair=tuple(sorted([ev.parent.name,other.parent.name]))
                check(ev.parent['kind']==other.parent['kind']=='prism',f'Inter-part intersection: {pair}')
                contacts.add(pair)
        boxes.append((ev,bounds))
    return sorted(contacts)


def glyphs(labels):
    fonts={}
    for obj in labels.objects:
        if obj.type=='FONT':
            fonts.setdefault(obj.data.font,set()).update(ch for ch in obj.data.body if not ch.isspace())
    return prove_glyphs(labels,fonts)


def caption_paths(branch):
    # Render exclusion is inherited per path. A second link can still contribute.
    if branch.exclude or branch.collection.hide_render or branch.indirect_only:
        return
    yield branch
    for child in branch.children:
        yield from caption_paths(child)


def caption_visibility(scene,texts,dg,foreground):
    """Test actual ink against foreground geometry, not empty corners of text boxes."""
    cam=scene.camera
    toward=cam.matrix_world.to_quaternion()@Z
    near=cam.matrix_world.translation.dot(toward)-cam.data.clip_start
    view=cam.matrix_world.inverted()
    def bounds(ev):
        matrix=view@ev.matrix_world
        pts=[matrix@V(p) for p in ev.bound_box]
        return tuple(f(p[j] for p in pts) for f in (min,max) for j in (0,1)),max(p.z for p in pts)
    meshes=[(ev,*bounds(ev)) for obj in foreground for ev in [obj.evaluated_get(dg)]]
    for o in texts:
        ev=o.evaluated_get(dg)
        corners=[ev.matrix_world@V(p) for p in ev.bound_box]
        # Anchor the typesetting, not a tessellator's subpixel extrema.
        # Zero disables the layout constraint; even tiny nonzero dimensions can reflow text.
        boxes=ev.data.text_boxes
        check(ev.data.align_x==ev.data.align_y=='CENTER' and
              len(boxes)==1 and abs(boxes[0].x)<=1e-6 and abs(boxes[0].y)<=1e-6 and
              boxes[0].width==0 and boxes[0].height==0 and
              ev.data.offset_x==ev.data.offset_y==0 and same(ev.matrix_world.translation,V(o['anchor'])),
              'Caption ink position: '+o.name)
        area,_=bounds(ev)
        back=min((view@p).z for p in corners)
        candidates=[m for m,r,z in meshes if z>back and overlaps(r,area)]
        if not candidates:
            continue
        mesh=ev.to_mesh()
        try:
            check(len(mesh.polygons),'Missing caption geometry: '+o.name)
            for obj in candidates:
                inv=obj.matrix_world.inverted()
                for face in mesh.polygons:
                    start=ev.matrix_world@face.center+toward*.0001
                    ray=inv.to_3x3()@toward*(near-start.dot(toward))
                    check(not obj.ray_cast(inv@start,ray.normalized(),distance=ray.length)[0],
                          'Obscured caption: '+o.name)
        finally:
            ev.to_mesh_clear()


def annotations(scene,data,source,tagged,dg):
    texts=[o for o in scene.objects if o.type=='FONT']
    if not tagged:
        # Only compare legacy owner groups explicitly tied to external captions.
        verified=[]
        for key,choices in (source or {}).get('labels',{}).items():
            found=[o.data.body for o in texts if o.get('owner')==key]
            if found:
                check(instance(' '.join(found)) in {instance(x) for x in choices},
                      'Legacy caption: '+key)
                verified.append(key)
        return dict(status='UNVERIFIED',checked_owners=verified,reason='No complete owner/anchor contract')
    expected=Counter(('part',p['id'],caption(p)) for p in data['parts'] if caption(p))
    expected.update(('zone',z['label'],z['label']) for z in data.get('zones',[]))
    expected.update(('channel',c,c) for c in data['channels'])
    if scene.get('studio_legend'):
        from studio import legend_kinds, legend_name
        # Older scenes have uppercase captions. Never accept either spelling
        # indiscriminately for a newly generated file.
        notation=scene.get('legend_notation',0)
        check(notation in (0,1),'Unknown legend notation')
        check(all(peer.get('legend_notation',0)==notation for peer in bpy.data.scenes
                  if peer.get('studio_legend') and peer.get('optical_layout')==scene.get('optical_layout')),
              'Inconsistent legend notation between views')
        expected.update(('legend',k,legend_name(k) if notation else k.upper()) for k in legend_kinds(data))
    actual=Counter((o.get('category'),o.get('owner'),o.data.body) for o in texts)
    check(actual==expected,f'Caption mismatch: missing {expected-actual}, extra {actual-expected}')
    for o in texts:
        check(o.get('role')=='label' and 'anchor' in o and same(o.matrix_world.translation,V(o['anchor'])),
              'Label position: '+o.name)
    index=json.loads(scene.get('label_index','[]'))
    slots=Counter((cat,owner,tuple(point)) for cat,owner,point in index)
    keys=[o for o in scene.objects if o.get('role')=='swatch' and 'anchor' in o]
    for o in keys:
        ev=o.evaluated_get(dg)
        center=ev.matrix_world@(sum(map(V,ev.bound_box),V())/8)
        check(o.get('category')=='swatch' and o.get('owner')==o.get('channel') and
              same(ev.matrix_world.translation,V(o['anchor'])) and same(center,V(o['anchor'])),
              'Legend position: '+o.name)
    check(slots==Counter((o['category'],o['owner'],tuple(o['anchor'])) for o in texts+keys),
          'Label identity or slot changed: '+scene.name)
    paths=list(caption_paths(dg.view_layer.layer_collection))
    foreground={obj for branch in paths for obj in branch.collection.objects
                if obj.type=='MESH' and obj.visible_camera and not obj.hide_render}
    # Viewport-only hiding must not remove a real blocker from mesh evaluation.
    with evaluate_for_readback(scene,extra=(*paths,*(p.collection for p in paths),*foreground)):
        caption_visibility(scene,texts,bpy.context.evaluated_depsgraph_get(),foreground)
    return dict(status='PASS',objects=len(texts),
                font_fallbacks=[o.data.body for o in texts if o.data.get('legend_fallback')])


def used_materials(obj,dg):
    # The active slot is UI selection, not evidence of surface assignment.
    if obj.type=='MESH':
        obj=obj.evaluated_get(dg)
    faces=obj.data.polygons if obj.type=='MESH' else obj.data.body_format
    slots=obj.material_slots
    return {slots[i].material.original if i<len(slots) and slots[i].material else None
            for i in {p.material_index for p in faces}}


def rings_intact(root,dg):
    bands=[o for o in root.children if o.get('identifier_ring')]
    if root['kind'] in PLATES:
        strips=[o for o in root.children if o.get('plate_strip')]
        finish=root.get('ring_finish')
        return (not bands and len(strips)==4 and finish and
                finish.get('ring_kind')==root['kind'].split('_')[0] and
                all(not o.hide_render and o.visible_camera and used_materials(o,dg)=={finish} for o in strips))
    if root['kind'] not in ('hwp','qwp','polarizer','filter','lens'):
        return not bands
    finish=root.get('ring_finish')
    if not bands or not finish or finish.get('ring_kind')!=root['kind'] or len(bands)!=root.get('ring_count'):
        return False
    # The separate studio review runs after inspect restores viewport switches.
    # Hidden objects can otherwise return the original mesh, not the shape keys.
    if any(not o.visible_get(view_layer=dg.view_layer) for o in (root,*bands)):
        groups={c for o in (root,*bands) for c in o.users_collection}
        with evaluate_for_readback(dg.scene,*groups):
            dg.view_layer.update()
            return _ring_geometry(root,bands,finish,dg)
    return _ring_geometry(root,bands,finish,dg)


def _ring_geometry(root,bands,finish,dg):
    local=root.evaluated_get(dg).matrix_world.inverted_safe()
    seats=set()
    for o in bands:
        seat=o.get('ring_seat')
        if (not o.visible_camera or o.hide_render or used_materials(o,dg)!={finish}
                or seat is None or len(seat)!=4):
            return False
        x,length,diameter,bore=seat
        if x in seats or not (length>0 and 0<bore<diameter):
            return False
        seats.add(x)
        ev=o.evaluated_get(dg)
        transform=local@ev.matrix_world
        used={loop.vertex_index for loop in ev.data.loops}
        points=[transform@ev.data.vertices[i].co for i in used]
        if not points:
            return False
        axes=list(zip(*points))
        center=V([(min(a)+max(a))/2 for a in axes])
        size=V([max(a)-min(a) for a in axes])
        if min(size)<1e-5 or abs(center.y)>1e-4 or abs(center.z)>1e-4:
            return False
        # Measure the inner rim as well: a wider bore can erase the face
        # without changing the outside envelope. Rotation about X is free.
        radii=[p.yz.length for p in points]
        if (abs(center.x-x)>1e-4 or abs(size.x-length)>1e-4 or
                any(abs(span-diameter)>.005*diameter for span in size[1:]) or
                abs(2*min(radii)-bore)>1e-4 or abs(2*max(radii)-diameter)>1e-4):
            return False
    return abs(sum(seats))<1e-4*len(seats)


def block_shell(ev):
    """The native eight corners must actually bound six outward faces."""
    mesh=ev.data
    error='Incomplete optical block: '+ev.name
    check(len(mesh.vertices)==8,error)
    # One quad or two triangles per side. Opposite windings on shared edges
    # rule out duplicate triangles, reversed faces and open seams.
    edges=Counter()
    sides=Counter()
    for poly in mesh.polygons:
        ids=poly.vertices[:]
        check(len(ids) in (3,4) and len(set(ids))==len(ids),error)
        axis=max(range(3),key=lambda j:abs(poly.normal[j]))
        sign=1 if poly.normal[axis]>0 else -1
        plane=max(sign*v.co[axis] for v in mesh.vertices)
        check(abs(poly.normal[axis])>.99999 and
              all(abs(sign*mesh.vertices[i].co[axis]-plane)<1e-5 for i in ids),error)
        sides[axis,sign]+=len(ids)-2
        edges.update(zip(ids,ids[1:]+ids[:1]))
    check(len(sides)==6 and all(n==2 for n in sides.values()) and
          all(n==edges[b,a]==1 for (a,b),n in edges.items()),error)


def catalog_check(root,dg):
    children=[o for o in root.children if o.type=='MESH']
    check(len(children)==root.get('catalog_count'),'Catalog assembly: '+root.name)
    local=root.evaluated_get(dg).matrix_world.inverted()
    for o in children:
        ev=o.evaluated_get(dg)
        mat=o.get('catalog_mat')
        check(o.get('catalog_owner')==root and not o.hide_render and o.visible_camera and
              mat and used_materials(o,dg)=={mat} and finish_signature(mat)==o.get('catalog_surface'),
              'Catalog finish or owner: '+o.name)
        frame=local@ev.matrix_world
        points=[v for pt in ev.bound_box for v in frame@V(pt)]
        seat=o.get('catalog_bounds',[])
        check(len(seat)==len(points) and all(abs(a-b)<1e-4 for a,b in zip(seat,points)),
              'Catalog seating: '+o.name)
        if o.get('optic_type') in BLOCKS:
            block_shell(ev)


def physical(node,root,face,axis,dg):
    i=node['id']
    check(face.get('optic_type')==node['kind'],'Optic type: '+i)
    if face.get('role')!='imported':
        finishes=used_materials(face,dg)
        check(finishes and all(m and m.name==face.get('finish') for m in finishes),'Optic finish: '+i)
    check(root.get('setting_symbol')==node.get('setting'),'Setting symbol: '+i)
    if 'angle' in node:
        angle=node['angle']
        check(isclose(root.get('setting_deg',float('inf')),angle,abs_tol=.0001),'Setting readback: '+i)
        if node['kind'] in PLATES|{'qwp','hwp','polarizer'}:
            marks=[o for o in root.children if o.get('dial')==i]
            check(len(marks)==1,'Missing dial: '+i)
            t=radians(angle)
            # Zero is bench-up, not the (possibly rolled) parent's local Z.
            expected=cos(t)*Z-sin(t)*Z.cross(axis)
            frame=marks[0].evaluated_get(dg).matrix_world
            offset=(.15*axis+.483*expected)*node.get('scale',1)
            if node['kind'] in PLATES:
                offset=(.15*axis+.064*expected-(node['aperture']+.28)*Z.cross(axis))*node.get('scale',1)
            check(same((frame.to_3x3()@Z).normalized(),expected) and
                  same(frame.translation-root.matrix_world.translation,offset),'Dial orientation: '+i)
    else:
        check('setting_deg' not in root and not any('dial' in o for o in root.children),
              'Unexpected dial value: '+i)
    if node['kind']=='prism' and 'body' in node:
        check(root.parent and root.parent.get('body')==node['body'],'Assembly: '+i)
        # The reflective strip has a small edge inset. Measure the glass, not the strip.
        glass=[o for o in root.children if o.get('glass_for')==i]
        check(len(glass)==1,'Missing prism: '+i)
        obj=glass[0]
        reach=node['span']/2**.5
        actual=[obj.matrix_world@v.co for v in obj.data.vertices]
        expected=[root.matrix_world@V((x,y,z)) for z in (-.43,.43)
                  for x,y in ((0,-reach),(reach,0),(0,reach))]
        check(len(actual)==len(expected) and
              all(any(same(u,v) for v in actual) for u in expected),
              'Prism geometry: '+i)


def active_face(root,face,radius,dg):
    """Probe the evaluated native surface, not the transform of its origin.

    In port coordinates +X is the optical normal. The generated solids are
    centered about their declared offset, including the recessed beam stop.
    """
    ev=face.evaluated_get(dg)
    frame=root.matrix_world.inverted()@ev.matrix_world
    center=V(face['offset'])
    points=[frame@v.co-center for v in ev.data.vertices]
    error='Active face: '+face['face']
    check(points and all(abs(min(v[i] for v in points)+max(v[i] for v in points))<2e-4
                         for i in range(3)),error+' center')
    tree=BVHTree.FromPolygons(points,[p.vertices[:] for p in ev.data.polygons])
    reach=max(v.x for v in points)+1
    r=radius/root.scale.x
    # Only these native solids place a front face at the port plane.
    # Other optics are centered or intentionally recessed (beam stop).
    front={'laser':1,'mirror':1,'apd':-1,'detector':-1}.get(root['kind'])
    # Center and a minimal clear footprint; not a physical throughput model.
    for y,z in ((0,0),(r,0),(-r,0),(0,r),(0,-r)):
        for sign in (-1,1):
            hit,normal,_,_=tree.ray_cast(V((sign*reach,y,z)),-sign*X)
            check(hit is not None and sign*hit.x>0 and sign*normal.x>0,error+' aperture')
            # The rim may hit an edge bevel; only the center defines the normal.
            if y==z==0:
                check(same(normal,sign*X),error+' normal')
                if sign==front:
                    check(abs(center.x+hit.x)<1e-4,error+' interface')


def beam_section(ray,start,end,dg):
    # Generated drums have two end n-gons and quad walls. Do not infer
    # one end from the other or certify arbitrary remeshed surfaces.
    obj=ray.evaluated_get(dg)
    mesh=obj.data
    check(mesh.polygons,'Beam section empty: '+ray.name)
    caps=[p for p in mesh.polygons if len(p.vertices)>4]
    axis=(end-start).normalized()
    basis=obj.matrix_world.to_3x3()
    # Measure in local XY before applying the projected area scale. Projecting
    # the full axial length first can fake a nonzero width from float noise.
    area=abs(axis.dot(basis.col[0].cross(basis.col[1])))
    def section(points):
        offsets=[p.xy-points[0].xy for p in points]
        edge=max(offsets,key=lambda r:r.length_squared)
        check(any(abs(edge.cross(v))*area>1e-10 for v in offsets),
              'Beam section collapsed: '+ray.name)
    if len(caps)==2:
        ends=[[mesh.vertices[k].co for k in p.vertices] for p in sorted(caps,key=lambda p:p.center.z)]
    else:
        # Triangulation changes faces, not the generated drum's two vertex rings.
        points=[mesh.vertices[i].co for i in {k for p in mesh.polygons for k in p.vertices}]
        section(points)
        rings={}
        for p in points:
            rings.setdefault(p.z,[]).append(p)
        if len(rings)!=2:
            # For arbitrary remeshing only reject demonstrably unreachable ports.
            lateral=axis.orthogonal().normalized()
            offsets=[obj.matrix_world@p-start for p in points]
            for direction in (axis,lateral,axis.cross(lateral)):
                values=[p.dot(direction) for p in offsets]
                check(min(values)<=.0001 and max(values)>=(end-start).dot(direction)-.0001,
                      'Off-center: '+ray.name)
            return False
        ends=[rings[z] for z in sorted(rings)]
    for points,anchor in zip(ends,(start,end)):
        center=obj.matrix_world@(sum(points,V())/len(points))
        check(same(center,anchor) and all(abs((obj.matrix_world@p-anchor).dot(axis))<.0001
              for p in points),'Off-center: '+ray.name)
        section(points)
    # Every rim edge needs a wall; every seam must also close.
    edges=Counter(edge for face in mesh.polygons for edge in face.edge_keys)
    check(all(n==2 for n in edges.values()),'Beam wall open: '+ray.name)
    walls=[p for p in mesh.polygons if len(p.vertices)<=4]
    if len(caps)!=2 or any(len(p.vertices)!=4 for p in walls):
        return False
    rims=[set(cap.edge_keys) for cap in caps]
    check(len(walls)==len(rims[0])==len(rims[1]) and
          all(len(rim.intersection(w.edge_keys))==1 for w in walls for rim in rims),
          'Beam wall disconnected: '+ray.name)
    return True


def display_bindings(scene,channels,version,dg):
    """Check material identity, not a prescribed palette or wavelength."""
    pieces=[o for o in scene.objects if o.get('role') in ('ray','glow','arrow','swatch')]
    keys=[o for o in pieces if o['role']=='swatch']
    check(len(keys)==len(channels),'Channel binding: legend count')
    if version==1:  # Neither a mutable name nor a selected slot proves identity.
        return 'UNVERIFIED'
    check(Counter(o.get('channel') for o in keys)==Counter(channels.keys()),'Channel binding: legend')
    # Original schema 2 had material pointers, but no anchored swatches or material tags.
    anchored=any('anchor' in k for k in keys)
    roles={'ray':'Path','arrow':'Path','glow':'Glow','swatch':'Key'}
    for o in pieces:
        mat=o.get('display_material')
        check(o.get('channel') in channels and mat and used_materials(o,dg)=={mat},
              'Channel binding: '+o.name)
        if anchored or 'display_role' in mat:
            check(anchored and mat.get('display_role')==roles[o['role']] and
                  mat.get('channel')==o['channel'],'Channel binding: '+o.name)
    return 'PASS' if anchored else 'UNVERIFIED'


def arrows(scene, paths, dg):
    """Check tapered geometry, not an object name or a possibly mirrored axis."""
    bound=scene.get('arrow_bindings',False)
    legacy=scene.get('optics_readback')==1
    expected={}
    for i,k,_,channel,a,b in paths:
        ref=i+'.'+k
        ray=scene.objects['Ray.'+ref]
        check(bound or 'has_arrow' not in ray,'Missing arrow contract: '+ref)
        if bound:
            check(ray.get('segment')==ref and 'has_arrow' in ray,'Arrow contract: '+ref)
            if not ray['has_arrow']:
                continue
        expected[ref]=(channel,a.lerp(b,.55),(b-a).normalized())
    for obj in scene.objects:
        if obj.get('role')!='arrow':
            continue
        ev=obj.evaluated_get(dg)
        ends=[]
        for face in ev.data.polygons:
            if len(face.vertices)>4:
                pts=[ev.matrix_world@ev.data.vertices[j].co for j in face.vertices]
                center=sum(pts,V())/len(pts)
                ends.append((max((v-center).length for v in pts),center))
        check(len(ends)==2,'Arrow shape: '+obj.name)
        (tip,t),(base,b)=sorted(ends,key=lambda pair:pair[0])
        check(0<tip<base and (t-b).length>0,'Arrow taper: '+obj.name)
        # Schema 1 supplied geometry but no channel tag. Still check its
        # evaluated taper and position, never certify missing bindings.
        matches=[ref for ref,(ch,anchor,axis) in expected.items()
                 if (not bound or obj.get('segment')==ref)
                 and (obj.get('channel')==ch or (legacy and not bound and 'channel' not in obj))
                 and same((t+b)/2,anchor) and same((t-b).normalized(),axis)]
        check(matches,'Arrow direction or segment: '+obj.name)
        del expected[matches[0]]
    check(not bound or not expected,'Missing arrow: '+str(sorted(expected)))
    return 'PASS' if bound else 'UNVERIFIED'


@contextmanager
def evaluate_for_readback(s,*collections,extra=()):
    """Temporarily expose generated meshes and labels, never render switches."""
    if bpy.context.scene!=s:
        bpy.context.window.scene=s
    hidden=[]
    try:
        items=list(extra)
        for col in collections:
            branches=[layer.layer_collection.children.get(col.name) for layer in s.view_layers]
            items.extend((col,*branches,*col.objects))
        for item in items:
            if item and item.hide_viewport:
                item.hide_viewport=False
                hidden.append(item)
        yield
    finally:
        for item in reversed(hidden):
            item.hide_viewport=True


def complete_layer(s,required,collections=()):
    # Never assemble a fictitious complete view from different render layers.
    layers=[layer for layer in s.view_layers if layer.use]
    for layer in layers:
        layer.update()
    def available(layer):
        for col in collections:
            branch=layer.layer_collection.children.get(col.name)
            if col.hide_render or not branch or branch.exclude or branch.holdout or branch.indirect_only:
                return False
        if not required.issubset(layer.objects.keys()):
            return False
        return all(not (o.holdout_get(view_layer=layer) or o.indirect_only_get(view_layer=layer))
                   for o in layer.objects if o.name in required)
    complete=next((layer for layer in layers if available(layer)),None)
    check(complete is not None,'Render layer missing or incomplete: '+s.name)
    check(not any(layer.material_override for layer in layers),'Material override: '+s.name)
    bpy.context.window.view_layer=complete
    dg=bpy.context.evaluated_depsgraph_get()
    toward=s.camera.evaluated_get(dg).matrix_world.to_quaternion()@Z
    for name in required:
        obj=s.objects[name]
        check(all(m.show_render==m.show_viewport for m in obj.modifiers),
              'Render/viewport modifier mismatch: '+name)
        if obj.type=='FONT' or obj.get('role') in ('label','swatch'):
            frame=obj.evaluated_get(dg).matrix_world.to_3x3()
            normal=frame.col[0].cross(frame.col[1])
            facing=normal.normalized().dot(toward)
            # A swatch can be two-sided; a glyph must not read backwards.
            check(normal.length>1e-10 and abs(facing)>1e-6 and
                  (obj.type!='FONT' or (facing>0 and obj.data.size>0)),
                  'Camera visibility: mirrored text or edge-on label: '+name)


def inspect(s,data,constraints=None,*,evidence=None):
    labels=s.collection.children['Annotations / '+s.name]
    geometry=[c for c in s.collection.children if c.name in
              ('01 / Optical centers','02 / Components','03 / Propagation','Studio / '+s.name)]
    with evaluate_for_readback(s,labels,*geometry):
        return _inspect(s,data,constraints,evidence,labels)


def _inspect(s,data,constraints,evidence,labels):
    coverage={}
    pos,axes,ports=solve(data,constraints,coverage=coverage)
    version=s.get('optics_readback')
    tagged=version in (1,2)
    required={o.name for o in s.objects if o.type in ('MESH','FONT') and
              (o.get('role') in ('ray','glow','arrow','label','swatch','optic','miniature')
               or 'dial' in o or 'face' in o)}
    # Clipping and obstruction use this same evaluated geometry.
    mounted={o.name for o in s.objects if o.type=='MESH' and o.get('role')=='hardware'
             and o.parent and o.parent.name.startswith('Port.')}
    required.update(mounted)
    complete_layer(s,required,[col for col in s.collection.children if col==labels or
                               col.name in ('02 / Components','03 / Propagation')])
    proof=glyphs(labels)
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    roots={o.name[5:]:o for o in s.objects if o.name.startswith('Port.')}
    check(set(roots)==set(pos),'Missing or extra port')
    faces={o['face']:o for o in s.objects if 'face' in o}
    for node in data['parts']:
        i=node['id']
        root=roots[i]
        face=faces[i]
        check(root['kind']==node['kind'] and face.parent==root, 'Part identity: '+i)
        check(same(root.matrix_world.translation,pos[i]) and same(root.matrix_world.to_quaternion()@X,axes[i]),
              'Center/axis drift: '+i)
        check(same(root.scale,V((node.get('scale',1),)*3)), 'Scale changed: '+i)
        check(same(face.location,V(face['offset'])), 'Optic moved: '+i)
        if tagged:
            physical(node,root,face,axes[i],dg)
        v2=s.get('standard')==STANDARD
        if v2 or 'function' in node or 'function' in root:
            check(root.get('function')==node.get('function',node['kind']),'Function readback: '+i)
            check(root.get('specification')==json.dumps(specification(node),sort_keys=True),
                  'Specification readback: '+i)
        if v2 and face.get('role')!='imported':
            catalog_check(root,dg)
        if face['role']=='imported':
            pt,normal=mirror_check(face,dg)
            check(same(pt,pos[i]) and same(normal,axes[i]),'Mirror surface: '+i)
        else:
            axis=X if node['kind'] in SPLITTERS|BLOCKS|{'prism','linbo3','yvo4','bbo','compensator'} else Z
            check(same(face.matrix_world.to_quaternion()@axis,axes[i]), 'Face rotated: '+i)
            if node['kind'] in BLOCKS:
                ev=face.evaluated_get(dg)
                if not v2:
                    block_shell(ev)
                half=V((node['depth']/2,node['aperture'],.37))
                corners=[ev.matrix_world@v.co for v in ev.data.vertices]
                check(len(corners)==8 and all(any(same(q,root.matrix_world@V((x,y,z))) for q in corners)
                      for x in (-half.x,half.x) for y in (-half.y,half.y) for z in (-half.z,half.z)),
                      'Relay aperture changed: '+i)
    if tagged:
        for body,(a,b) in coverage['mated_prisms'].items():
            check(roots[a].parent==roots[b].parent,'Split assembly: '+body)
    for obj in s.objects:
        if obj.get('role')=='hardware':
            # Only the old studio's table geometry was intentionally unparented.
            if version!=2 and any(c.name=='Studio / '+s.name for c in obj.users_collection):
                continue
            check(obj.parent in roots.values(),'Hardware owner missing: '+obj.name)
    obstruction=dict(surface='UNVERIFIED',containment='UNVERIFIED',centerline='UNVERIFIED',pairs=[])
    if evidence is not None:
        evidence['obstruction']=obstruction
    contacts=interferences(s.objects,dg,tagged,obstruction)
    actual=[o for o in s.objects if o.get('role')=='ray']
    paths=segments(data,pos)
    if s.get('standard')==STANDARD:
        check(all(not o.get('foot') and not o.get('post') for r in roots.values()
                  if r['kind']=='cut' for o in r.children),'Materialized cut')
    check(len(actual)==len(paths),'Ray count changed')
    unchecked=[]
    radii={i:0 for i in roots}
    for i,key,j,color,start,end in paths:
        ray=s.objects['Ray.'+i+'.'+key]
        radius=max(ray.dimensions[:2])/2
        radii[i]=max(radii[i],radius)
        radii[j]=max(radii[j],radius)
        check(ray['to']==j and ray['channel']==color,'Beam identity: '+ray.name)
        if key.startswith('~'):
            part=next(p for p in data['parts'] if p['id']==i)
            track=next(t for name,_,t in runs(part) if name==key[1:])
            check(ray.get('arrival')==track['from'],'Track arrival: '+ray.name)
            mesh=ray.evaluated_get(dg)
            inv=roots[i].matrix_world.inverted()
            local=(inv@mesh.matrix_world@v.co for v in mesh.data.vertices)
            check(all(abs(p.y)<part['aperture'] and abs(p.z)<.37 for p in local),
                  'Outside aperture: '+i)
        if tagged:
            if not beam_section(ray,start,end,dg):
                unchecked.append(ray.name)
            for field in ('role','wavelength_nm'):
                value=data.get('beam_info',{}).get(i+'.'+key,{}).get(field)
                check(ray.get('beam_'+field)==value,'Beam metadata: '+ray.name)
        else:
            for sign,anchor in [(-1,i),(1,j)]:
                check(same(ray.matrix_world@(Z*sign*ray.bound_box[6][2]),pos[anchor]),'Off-center: '+ray.name)
    for i,root in roots.items():
        node=next(n for n in data['parts'] if n['id']==i)
        if 'tracks' in node:
            # Check finite clearance again on the actual saved beam, not just its center.
            for t in node['tracks'].values():
                if node['kind'] in SPLITTERS:
                    check(abs(t['in'])+2**.5*radii[i]/root.scale.x<.59,'Outside splitter film: '+i)
        # Graphic cuts have a hole; imported mirrors and shared relays use
        # the specialized surface checks above.
        if root['kind'] not in BLOCKS|{'cut'} and faces[i]['role']!='imported':
            active_face(root,faces[i],radii[i],dg)
    boxes=[]
    view=s.camera.matrix_world.to_quaternion()@Z
    eye=s.camera.matrix_world.translation
    camera=s.camera.data
    def in_depth(point):
        return camera.clip_start<=(eye-point).dot(view)<=camera.clip_end
    for obj in s.objects:
        if obj.type not in ('MESH','FONT'):
            continue
        materials=used_materials(obj,dg)
        check(not obj.hide_render and ((materials and None not in materials) or obj.get('role')=='imported'),
              'Hidden or missing material: '+obj.name)
        if obj.get('role') in ('ray','glow','arrow','label','swatch','optic') or 'dial' in obj or 'face' in obj:
            check(obj.visible_camera,'Camera visibility: '+obj.name)
        if obj.name in required:
            ev=obj.evaluated_get(dg)
            # Only refine a suspect housing box: its empty corners can be clipped.
            if not all(in_depth(ev.matrix_world@V(pt)) for pt in ev.bound_box):
                check(obj.name in mounted and all(in_depth(ev.matrix_world@v.co) for v in ev.data.vertices),
                      'Depth clip: '+obj.name)
        if obj.parent and obj.parent.name.startswith('Port.'):
            for corner in obj.bound_box:
                v=world_to_camera_view(s,s.camera,obj.matrix_world@V(corner))
                check(0<v.x<1 and 0<v.y<1, 'Out of frame: '+obj.name)
        if obj.get('role') in ('label','swatch'):
            ev=obj.evaluated_get(dg)
            corners=[world_to_camera_view(s,s.camera,ev.matrix_world@V(p)) for p in ev.bound_box]
            box=tuple(f(p[j] for p in corners) for f in (min,max) for j in (0,1))
            check(min(box)>0 and max(box)<1,'Cropped label: '+obj.name)
            for other,r in boxes:
                check(not overlaps(r,box),f'Label overlap: {other} / {obj.name}')
            boxes.append((obj.name,box))
        if obj.get('role')!='hardware' or not obj.parent:
            continue
        ev=obj.evaluated_get(dg)
        inv=ev.matrix_world.inverted()
        for i,_,j,_,start,end in paths:
            inset=EPS*(end-start).normalized()
            a,b=inv@(start+inset),inv@(end-inset)
            delta=b-a
            hit=ev.ray_cast(a,delta.normalized(),distance=delta.length)[0]
            if hit:
                obstruction.update(centerline='FAIL',hit=[i,j,obj.name])
                raise ValueError(f'Blocked {i}->{j} by {obj.parent.name} / {obj.name}')
    obstruction['centerline']='PASS'
    if tagged:
        obstruction['surface']='PASS'
        if not unchecked and not obstruction.get('unknown_solids') and all(pair[2]!='uncertain' for pair in obstruction['pairs']):
            obstruction['containment']='PASS'
    check(len(boxes)>0 and not labels.hide_render,'Missing annotations')
    words=annotations(s,data,constraints,tagged,dg)
    words['placement_review']=list(s.get('placement_review',[]))
    directions=arrows(s,paths,dg) if tagged else 'UNVERIFIED'
    bindings=display_bindings(s,data['channels'],version,dg) if tagged else 'UNVERIFIED'
    return dict(source_checks=coverage,annotation_check=words,channel_bindings=bindings,
                arrow_bindings=directions,
                finite_mesh=obstruction['containment'],obstruction=obstruction,
                unsupported_core_meshes=unchecked,
                parts=len(roots),rays=len(actual),ports=ports,labels=len(boxes),check_glyphs_visually=proof,
                internal_segments=len(paths)-len(ports),
                prism_contacts_for_review=contacts,
                centerline_hits=0,label_overlaps=0,geometry='checked; not physical validation')

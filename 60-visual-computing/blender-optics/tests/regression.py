"""Run on the procedural two-view splitter example; mutations are in memory only."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import json
from copy import deepcopy
import unittest
import bpy
import bmesh
from mathutils import Vector as V, Quaternion
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from layout import solve
from checks import inspect
from optics import merge

FILE=Path(sys.argv[sys.argv.index('--')+1]).resolve(strict=True)
DATA=json.loads((ROOT/'examples'/'splitter.json').read_text(encoding='utf-8'))


class Contract(unittest.TestCase):
    def test_generated_arrow_tapers_forward(self):
        from hardware import Parts
        from scene import beam
        mat=bpy.data.materials.new('Test beam')
        for radius in (.001,.00115,.003/2.6,.001154,.044,.14999):
            with self.subTest(radius=radius):
                group=bpy.data.collections.new('Beam test')
                parts=Parts(group,{(role,'probe'):mat for role in ('Path','Glow')})
                beam(parts,V(),V((4,0,0)),'probe',radius,True,'source.out')
                arrow=next(o for o in group.objects if o['role']=='arrow')
                base,tip=[max(v.co.xy.length for v in arrow.data.vertices if v.co.z*sign>0)
                          for sign in (-1,1)]
                self.assertGreater(base,tip)
                self.assertGreater(tip,0)
                if radius==.044:
                    self.assertAlmostEqual(tip,.003)

    def test_swap_terminal_assignments(self):
        d=deepcopy(DATA)
        d['rays'][1][2],d['rays'][3][2]='D2','D1'
        with self.assertRaisesRegex(ValueError,'Source mismatch'):
            solve(d)

    def test_reflection(self):
        d=deepcopy(DATA)
        d['parts'][2]['axis']=[1,0]
        with self.assertRaisesRegex(ValueError,'axis conflicts'):
            solve(d)

    def test_unlisted_intercept(self):
        d=deepcopy(DATA)
        d['parts'].append(dict(id='Other',kind='lens',at=[2,0]))
        with self.assertRaisesRegex(ValueError,'Unlisted intercept'):
            solve(d)

    def test_branches(self):
        d=json.loads((ROOT/'examples'/'branches.json').read_text(encoding='utf-8'))
        self.assertEqual(solve(d)[2]['PB.R'],'B2')

    def test_override_is_local(self):
        base={'colors':{'in':'#114455','straight':'#00aabb'}}
        task=merge(base,{'colors':{'in':'#774411'}})
        self.assertEqual(base['colors']['in'],'#114455')
        self.assertEqual(task['colors'],{'in':'#774411','straight':'#00aabb'})


class Reopened(unittest.TestCase):
    def setUp(self):
        bpy.ops.wm.open_mainfile(filepath=str(FILE),load_ui=False,use_scripts=False)
        self.s=bpy.data.scenes['light']
        self.objects=self.s.objects
        self.anchored=any(cat=='swatch' for cat,_,_ in json.loads(self.s.get('label_index','[]')))

    def reject(self,reason):
        with self.assertRaisesRegex(ValueError,reason):
            inspect(self.s,DATA)

    def test_shared_and_independent(self):
        other=bpy.data.scenes['bench']
        self.assertEqual(self.objects['Port.M'],other.objects['Port.M'])
        self.assertNotEqual(self.s.camera,other.camera)
        self.assertFalse(bpy.data.libraries or bpy.data.texts)
        self.assertEqual(inspect(self.s,DATA)['rays'],4)
        self.assertEqual(inspect(other,DATA)['rays'],4)

    def test_drift(self):
        self.objects['Ray.L.out'].location.y+=.1
        self.reject('Off-center')

    def test_moved_surface(self):
        next(o for o in self.objects if o.get('face')=='M').location.z+=.18
        self.reject('Optic moved')

    def test_mirror_normal(self):
        next(o for o in self.objects if o.get('face')=='M').rotation_quaternion=Quaternion()
        self.reject('Face rotated')

    def test_detector_axis(self):
        self.objects['Port.D2'].rotation_quaternion=Quaternion((0,0,1),.32)
        self.reject('axis drift')

    def test_evaluated_active_face(self):
        for ident,delta in [('S',(0,0,.58)),('D1',(.45,0,0)),('M',(0,.23,0))]:
            face=next(o for o in self.objects if o.get('face')==ident)
            with self.subTest(ident=ident):
                for v in face.data.vertices:
                    v.co+=V(delta)
                face.data.update()
                self.reject('Active face')
            for v in face.data.vertices:
                v.co-=V(delta)
            face.data.update()
        inspect(self.s,DATA)

    def test_active_plane_tilt(self):
        from mathutils import Matrix
        next(o for o in self.objects if o.get('face')=='S').data.transform(
            Matrix.Rotation(.24,4,'Y'))
        self.reject('Active face')

    def test_small_mesh_tilt(self):
        from mathutils import Matrix
        next(o for o in self.objects if o.get('face')=='M').data.transform(
            Matrix.Rotation(.01,4,'X'))
        self.reject('Active face')

    def test_narrow_detector(self):
        next(o for o in self.objects if o.get('face')=='D1').scale.x=.05
        self.reject('Active face')

    def test_wide_beam_on_beveled_rim(self):
        # Widen only the test beam; the aperture still covers its footprint.
        ray=self.objects['Ray.L.out']
        bpy.context.window.scene=self.s
        self.s.view_layers[0].update()
        for radius in (.145,.149):
            with self.subTest(radius=radius):
                factor=2*radius/ray.dimensions.x
                ray.scale.x*=factor
                ray.scale.y*=factor
                self.s.view_layers[0].update()
                self.assertAlmostEqual(ray.dimensions.x,2*radius,places=5)
                inspect(self.s,DATA)

    def test_recessed_interface(self):
        for ident in ('L','M','D1'):
            face=next(o for o in self.objects if o.get('face')==ident)
            scale=face.scale.z
            with self.subTest(ident=ident):
                face.scale.z*=.1
                self.reject('Active face: '+ident)
            face.scale.z=scale
        inspect(self.s,DATA)

    def test_mount_modifier_consistency(self):
        housing=next(o for o in self.objects['Port.D2'].children
                     if o.get('role')=='hardware' and any(m.type=='BEVEL' for m in o.modifiers))
        mod=next(m for m in housing.modifiers if m.type=='BEVEL')
        for visible,render in ((True,False),(False,True),(False,False),(True,True)):
            with self.subTest(viewport=visible,render=render):
                mod.show_viewport,mod.show_render=visible,render
                if visible!=render:
                    self.reject('Render/viewport modifier mismatch: '+housing.name)
                else:
                    inspect(self.s,DATA)

    def test_depth_clipping(self):
        camera=self.s.camera.data
        old=camera.clip_end
        camera.clip_end=camera.clip_start+.01
        self.reject('Depth clip')
        camera.clip_end=old
        camera.clip_start=old-.01
        self.reject('Depth clip')

    def test_obstruction(self):
        root=self.objects['Port.S']
        foot=min(root.children,key=lambda o:o.location.z)
        foot.location=root.matrix_world.inverted()@V((-1.7,0,1.25))
        self.reject('Blocked')

    def test_overlap(self):
        a,b=[o for o in self.objects if o.type=='FONT'][:2]
        b.location=a.location
        self.reject('Label overlap')

    def test_missing_material(self):
        self.objects['Ray.S.T'].data.materials.clear()
        self.reject('missing material')

    def test_missing_path_in_second_view(self):
        other=bpy.data.scenes['bench']
        other.collection.children.unlink(bpy.data.collections['03 / Propagation'])
        with self.assertRaisesRegex(ValueError,'Ray count'):
            inspect(other,DATA)

    def test_detached_support(self):
        foot=min(self.objects['Port.S'].children,key=lambda o:o.location.z)
        foot.parent=None
        foot.location=V((-1.7,0,1.25))
        self.reject('Hardware owner')

    def test_flat_core(self):
        self.objects['Ray.L.out'].scale.x=0
        self.reject('Beam section')

    def test_camera_hidden(self):
        next(o for o in self.objects if o.type=='FONT').visible_camera=False
        self.reject('Camera visibility')

    def test_assigned_material(self):
        if self.s.get('optics_readback')!=2:
            self.skipTest('Legacy splitter lacks material pointers')
        ray=self.objects['Ray.S.T']
        ray.active_material=self.objects['Ray.L.out'].active_material
        self.reject('Channel binding')

    def test_material_remap(self):
        if not self.anchored:
            self.skipTest('Legacy splitter lacks independent material tags')
        self.objects['Ray.S.T'].active_material.user_remap(self.objects['Ray.L.out'].active_material)
        self.reject('Channel binding')

    def test_unused_slot_and_rename(self):
        ray=self.objects['Ray.S.T']
        ray.active_material.name='User palette'
        ray.data.materials.append(None)
        ray.active_material_index=1
        expected='PASS' if self.anchored else 'UNVERIFIED'
        self.assertEqual(inspect(self.s,DATA)['channel_bindings'],expected)
        ray.data.polygons[0].material_index=1
        self.reject('missing material')

    def test_offset_mesh(self):
        mesh=self.objects['Ray.L.out'].data
        for v in mesh.vertices:
            v.co.x+=.3
        mesh.update()
        self.reject('Off-center')

    def test_truncated_entrance(self):
        mesh=self.objects['Ray.L.out'].data
        for v in mesh.vertices:
            if v.co.z<0:
                v.co.z=0
        mesh.update()
        self.reject('Off-center')

    def test_collapsed_exit(self):
        mesh=self.objects['Ray.L.out'].data
        for v in mesh.vertices:
            if v.co.z>0:
                v.co.x=v.co.y=0
        mesh.update()
        self.reject('Beam section')

    def test_swapped_legend_positions(self):
        if not self.anchored:
            self.skipTest('Legacy splitter lacks swatch anchors')
        a,b=[o for o in self.objects if o.get('role')=='swatch'][:2]
        a.location,b.location=b.location.copy(),a.location.copy()
        self.reject('Legend position')

    def test_hidden_path(self):
        self.objects['Ray.L.out'].visible_camera=False
        self.reject('Camera visibility')

    def test_triangulated_beam(self):
        ray=self.objects['Ray.L.out']
        ray.modifiers.new('Facets','TRIANGULATE')
        result=inspect(self.s,DATA)
        self.assertEqual(result['finite_mesh'],'UNVERIFIED')
        self.assertIn(ray.name,result['unsupported_core_meshes'])
        ray.location.y+=.012
        self.reject('Off-center')
        ray.location.y-=.012
        ray.scale.x=0
        self.reject('Beam section')

    def test_disconnected_caps(self):
        mesh=self.objects['Ray.L.out'].data
        bm=bmesh.new()
        try:
            bm.from_mesh(mesh)
            bmesh.ops.delete(bm,geom=[p for p in bm.faces if len(p.verts)==4],context='FACES')
            bm.to_mesh(mesh)
        finally:
            bm.free()
        self.reject('Beam wall')

    def test_evaluated_material(self):
        if self.s.get('optics_readback')!=2:
            self.skipTest('Legacy splitter lacks material pointers')
        ray=self.objects['Ray.L.out']
        group=bpy.data.node_groups.new('Assignment','GeometryNodeTree')
        for direction in ('INPUT','OUTPUT'):
            group.interface.new_socket(name='Geometry',in_out=direction,socket_type='NodeSocketGeometry')
        node=group.nodes.new('GeometryNodeSetMaterial')
        group.links.new(group.nodes.new('NodeGroupInput').outputs[0],node.inputs['Geometry'])
        group.links.new(node.outputs[0],group.nodes.new('NodeGroupOutput').inputs[0])
        mod=ray.modifiers.new('Assignment','NODES')
        mod.node_group=group
        node.inputs['Material'].default_value=ray.active_material
        inspect(self.s,DATA)
        node.inputs['Material'].default_value=self.objects['Ray.S.T'].active_material
        self.reject('Channel binding')
        mod.show_viewport=False
        self.reject('Render/viewport modifier mismatch')

    def test_render_override(self):
        layer=self.s.view_layers.new('Inactive')
        layer.use=False
        layer.material_override=self.objects['Ray.L.out'].active_material
        inspect(self.s,DATA)
        self.s.view_layers[0].material_override=layer.material_override
        self.reject('Material override')

    def test_render_layer(self):
        self.objects['Ray.L.out'].hide_set(True)
        inspect(self.s,DATA)
        groups=self.s.view_layers[0].layer_collection.children
        for name in ('03 / Propagation','Annotations / light'):
            groups[name].exclude=True
            self.reject('Render layer')
            groups[name].exclude=False

    def test_swapped_swatch_meshes(self):
        if not self.anchored:
            self.skipTest('Legacy splitter lacks swatch anchors')
        a,b=[o for o in self.objects if o.get('role')=='swatch'][:2]
        delta=b.location-a.location
        for o,shift in ((a,delta),(b,-delta)):
            offset=o.matrix_world.to_3x3().inverted()@shift
            for v in o.data.vertices:
                v.co+=offset
            o.data.update()
        self.reject('Legend position')

    def test_edge_on_caption(self):
        text=next(o for o in self.objects if o.type=='FONT')
        text.rotation_quaternion=text.rotation_quaternion@Quaternion((0,1,0),1.57079632679)
        self.reject('Camera visibility')


if __name__=='__main__':
    suite=unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__])
    if not suite.countTestCases() or not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful():
        raise RuntimeError('Regression failed or no tests found')

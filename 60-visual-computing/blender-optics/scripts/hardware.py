"""Original editable solids. All hardware is relative to a parent at its optical port."""
from math import sin, cos, tau, radians, pi
import bpy
from mathutils import Vector as V, Quaternion
from layout import Z, check
from catalog import SPLITTERS, PLATES
import json

X, Y = V((1,0,0)), V((0,1,0))
BLACK, STEEL, SILVER, GOLD = 'anodized', 'gunmetal', 'silver', 'brass'


def rgb(html):
    check(len(html)==7 and html[0]=='#', 'Expected #RRGGBB color')
    return tuple((v/255)**2.2 for v in bytes.fromhex(html[1:]))+(1,)


def material(name, color, metal=0., rough=.32, glow=0., glass=0.):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = rgb(color)
    if not glow and (glass or metal>=.5):
        m['finish_family']='glass' if glass else 'metal'
    tree = m.node_tree
    p = tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (0,0,0,1) if glow else rgb(color)
    if glow:
        p.inputs["Specular IOR Level"].default_value=0
    p.inputs["Metallic"].default_value = metal
    p.inputs["Roughness"].default_value = rough
    if glow:
        p.inputs['Emission Color'].default_value = rgb(color)
        p.inputs['Emission Strength'].default_value = glow
    if glass:
        p.inputs['Transmission Weight'].default_value = 0 if glow else .52
        p.inputs['IOR'].default_value = 1.48
        mix = tree.nodes.new('ShaderNodeMixShader')
        mix.inputs[0].default_value = glass
        clear = tree.nodes.new('ShaderNodeBsdfTransparent')
        tree.links.new(p.outputs[0], mix.inputs[1])
        tree.links.new(clear.outputs[0], mix.inputs[2])
        tree.links.new(mix.outputs[0], tree.nodes.get('Material Output').inputs[0])
    return m


def palette(cfg):
    colors = {BLACK:('#263342',.72,.27),STEEL:('#637386',.80,.24),
              SILVER:('#ced9e2',.86,.23), GOLD:('#daa057',.72,.24),
              'rubber':('#101420',.1,.42), 'chrome':('#e4f7ff',.93,.06),
              'blue':('#287cf0',.42,.24),'green':('#11aa8b',.46,.21),
              'led':('#50ffbf',.15,.3,2.),'warn':('#ffcc51',.23,.37),
              'glass':('#8ad5ec',.13,.08,0,.53),'film':('#53bfd5',.19,.1,0,.45),
              'violet':('#9c91ed',.15,.14,0,.42),'amber':('#ffaf42',.16,.15,0,.3)}
    # Dedicated, non-emissive identity finishes. Respect older palette overrides
    # without recoloring a laser, splitter or beam to match a retarder.
    custom=cfg.get('materials',{})
    colors.update(crystal_bd=('#79DBB9',.05,.21,0,.58),
                  crystal_compensator=('#A7CFFF',.12,.12,0,.31),
                  coating_ppbs=('#FFBD72',.19,.1,0,.32),coating_npbs=('#91D5D0',.19,.1,0,.35))
    for kind,color,legacy in [('hwp','#238BFF','blue'),('qwp','#10C878','green'),
                              ('polarizer','#F2B632',GOLD),('filter','#A875F5','violet'),
                              ('lens','#C8D7E5',STEEL)]:
        colors['ring_'+kind]=(custom.get(legacy,color),.32,.24)
    for kind,color,legacy in [('bbo','#BD97FF','violet'),('linbo3','#58DAEF','glass'),
                              ('yvo4','#FFAC36','amber')]:
        colors['crystal_'+kind]=(custom.get(legacy,color),.12,.12,0,.31)
    return {n:material(n,custom.get(n,c),*args) for n,(c,*args) in colors.items()}


def finish_signature(mat):
    """Generated finishes, not imported coatings or measured optical constants."""
    shader=mat.node_tree.nodes.get('Principled BSDF') if mat and mat.use_nodes else None
    check(shader is not None,'Missing catalog shader')
    sockets=[shader.inputs[k] for k in ('Base Color','Metallic','Roughness','Transmission Weight')]
    check(not any(s.is_linked for s in sockets),'Unexpected catalog texture')
    output=next((n for n in mat.node_tree.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output),None)
    check(output and output.inputs[0].is_linked,'Disconnected catalog finish')
    surface=output.inputs[0].links[0].from_node
    mix=None
    if mat.get('finish_family')=='glass':
        check(surface.type=='MIX_SHADER' and not surface.inputs[0].is_linked and
              surface.inputs[2].is_linked and surface.inputs[2].links[0].from_node.type=='BSDF_TRANSPARENT'
              and surface.inputs[1].is_linked,'Disconnected catalog glass')
        mix=surface.inputs[0].default_value
        surface=surface.inputs[1].links[0].from_node
    check(surface==shader,'Unexpected catalog shader')
    return json.dumps([*sockets[0].default_value,*(s.default_value for s in sockets[1:]),mix])


def seal(root):
    # Relative to the optical port, before instancing and camera placement.
    children=[o for o in root.children if o.type=='MESH']
    root['catalog_count']=len(children)
    for o in children:
        o['catalog_owner']=root
        o['catalog_mat']=o.active_material
        o['catalog_surface']=finish_signature(o.active_material)
        o['catalog_bounds']=[v for pt in o.bound_box for v in o.matrix_local@V(pt)]


class Parts:
    def __init__(self, collection, mats, parent=None):
        self.collection, self.mats, self.parent = collection, mats, parent

    def place(self, obj, at, rot=None, role='hardware'):
        self.collection.objects.link(obj)
        obj.parent = self.parent
        obj.location = at
        obj['role'] = role
        if rot is not None:
            obj.rotation_mode = 'QUATERNION'
            obj.rotation_quaternion = rot
        return obj

    def solid(self, name, at, verts, faces, key, rot=None, bevel=0, role='hardware'):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(verts, [], faces)
        mesh.update()
        mesh.materials.append(self.mats[key])
        obj = self.place(bpy.data.objects.new(name, mesh), at, rot, role)
        if self.parent and isinstance(key,str) and key.startswith('ring_'):
            # Bind by identity, not RGB or a mutable Blender display name.
            obj['plate_strip' if self.parent['kind'] in PLATES else 'identifier_ring']=True
            self.parent['ring_finish']=self.mats[key]
            self.parent['ring_count']=self.parent.get('ring_count',0)+1
            self.mats[key]['ring_kind']=key[5:]
        if self.parent and self.mats[key].get('finish_family'):
            obj['surface_family']=self.mats[key]['finish_family']
        if bevel:
            mod = obj.modifiers.new('Edge highlight','BEVEL')
            mod.width, mod.segments, mod.limit_method = bevel, 3, 'ANGLE'
            mod.harden_normals = True
            obj.modifiers.new('Face normals','WEIGHTED_NORMAL')
        return obj

    def box(self, at, size, key, bevel=.018, rot=None, **kw):
        x,y,z = (v/2 for v in size)
        return self.solid('Housing',at,[(i*x,j*y,k*z) for k in (-1,1)
                          for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],
                          [(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,i+4) for i in range(4)],
                          key,rot,bevel,**kw)

    def drum(self, at, r, length, key, axis=X, bore=0, bevel=.006, n=48, tip=None, **kw):
        """Cylinder, annulus or truncated cone; local +Z follows axis."""
        t = length/2
        profile = [(r,-t),(tip if tip is not None else r,t)]
        if bore:
            profile += [(bore,t),(bore,-t)]
        verts = [(a*cos(j*tau/n),a*sin(j*tau/n),h) for a,h in profile for j in range(n)]
        faces = []
        for k in range(4 if bore else 1):
            u,v = n*k,n*((k+1)%4)
            faces += [(u+j,u+(j+1)%n,v+(j+1)%n,v+j) for j in range(n)]
        if not bore:
            faces += [tuple(reversed(range(n))),tuple(range(n,2*n))]
        drum=self.solid('Barrel',at,verts,faces,key,Z.rotation_difference(axis),bevel,**kw)
        if drum.get('identifier_ring'):
            # Native annuli are coaxial with the carrier's local X axis.
            drum['ring_seat']=[V(at).x,length,2*r,2*bore]
        return drum

    def post(self, offset, top, height, stage):
        d = self.drum
        foot = X*offset-Z*height
        if stage:
            plate=self.box(foot+.08*Z,(1.32,1.16,.16),BLACK,.04)
            for sign in [-1,1]:
                d(foot+.19*Z+.38*sign*Y,.065,1.28,SILVER)
            self.box(foot+.29*Z,(.92,1,.15),STEEL)
            d(foot+.20*Z+.73*X,.11,.24,BLACK)
            foot += .36*Z
        else:
            plate=self.box(foot+.045*Z,(.82,.81,.09),BLACK,.036)
            for side in (-1,1):
                q=foot+.30*X+.29*side*Y+.094*Z
                d(q,.048,.023,SILVER,Z,n=18)
                d(q+.012*Z,.026,.007,'rubber',Z,n=6)
        plate['foot']=self.parent['kind']
        length = height-top-(.36 if stage else 0)
        check(length>.29, 'Insufficient post height; raise the common optical plane')
        for z,r,h,m in [(.038,.39,.076,BLACK),(.085,.355,.028,SILVER),(.121,.31,.05,STEEL),
                        (.22,.189,.19,BLACK),(.304,.185,.035,SILVER)]:
            d(foot+Z*z,r,h,m,Z)
        shaft_length=length-.3
        shaft=d(foot+Z*(length+.3)/2,.108,shaft_length,SILVER,Z)
        shaft['post']=self.parent['kind']
        shaft['mount_center']=list(shaft.location)
        shaft['mount_length']=shaft_length
        d(foot+.22*Z-.205*Y,.066,.095,STEEL,Y,n=28)
        d(foot+.22*Z-.255*Y,.041,.015,BLACK,Y,n=6)
        d(foot+Z*(length-.015),.165,.045,STEEL,Z)
        for a in [-1,1]:
            d(foot+.095*Z+a*.26*X,.044,.026,'rubber',Z,n=6)

    def shared_plate(self,node):
        # One continuous sheet, a clear rectangle and a single side adjuster.
        a=node['aperture']
        shade='ring_'+node['kind'].split('_')[0]
        for sign in (-1,1):
            self.box(sign*.445*Z,(.24,2*a+.32,.15),BLACK)
            self.box(sign*(a+.081)*Y,(.24,.16,.74),BLACK)
            self.box(sign*.481*Z,(.258,2*a+.26,.066),shade,.008)
            self.box(sign*.404*Z,(.246,2*a+.26,.018),SILVER,.004)
            self.box(sign*(a+.083)*Y,(.253,.074,.74),shade,.008)
        hub=-(a+.28)*Y
        self.drum(hub,.16,.18,STEEL)
        self.drum(hub+.1*X,.136,.04,SILVER)
        self.drum(hub+.13*X,.11,.035,BLACK)
        if 'angle' in node:
            angle=radians(node['angle'])
            tick=self.box(hub+.15*X+.064*(cos(angle)*Z-sin(angle)*Y),
                          (.01,.019,.074),'warn',.002,Quaternion(X,angle))
            tick['dial']=node['id']
        return self.box(V(),(node['depth'],2*a,.74),'film',0,role='optic')

    def port(self, node, height, proto):
        k = node['kind']
        d,b = self.drum,self.box
        stage = node.get('stage',False)
        if k in PLATES:
            self.post(0,.52,height,stage)
            surface=self.shared_plate(node)
        elif k=='bd':
            depth,a=node['depth'],node['aperture']
            self.post(0,.51,height,stage)
            b(-.445*Z,(depth+.1,2*a+.2,.15),STEEL)
            for sign in (-1,1):
                b(sign*(a+.048)*Y,(depth+.075,.09,.83),BLACK)
                b(sign*(a+.048)*Y+.412*Z,(depth,.078,.036),SILVER,.006)
                b(sign*(a+.048)*Y+.438*Z,(depth*.76,.064,.024),'crystal_bd',.004)
            surface=b(V(),(depth,2*a,.74),'crystal_bd',0,role='optic')
        elif k=='relay':
            self.post(0,.47,height,stage)
            width=2*node['aperture']
            b(-.42*Z,(node['depth'],width+.08,.10),STEEL)
            surface=b((0,0,0),(node['depth'],width,.74),'glass',0,role='optic')
        elif k=='cut':
            # A graphic terminator, not a detector or dump.
            surface=d((0,0,0),.18,.018,'warn',bore=.135,bevel=0,role='optic')
        elif k in ('laser','apd','detector'):
            laser = k=='laser'
            s = -1 if laser else 1
            length,width = (1.92,1.15) if laser else (.99,.89)
            center = s*(.29+length/2)*X
            self.post(center.x,.46,height,stage)
            b(center-.42*Z,(length+.09,width+.06,.11),STEEL,.035)
            b(center,(length,width,.78),BLACK,.056)
            b(center+.389*Z,(length-.065,width-.06,.035),BLACK,.01)
            for j in range(4):
                d(s*(.112+j*.021)*X,.251,.012,STEEL,bore=.237,bevel=.003)
            for j in range(9):
                b(center+.413*Z+X*(j-4)*length*.07,(.027,width*.77,.017),'rubber',.004)
            for sign in [-1,1]:
                b(center+sign*Y*width*.5,(length*.8,.016,.39),STEEL,.005)
                b(center+sign*Y*(width*.5+.01)+.1*Z,(length*.57,.015,.029),'blue' if laser else 'silver',.003)
                for end in [-1,1]:
                    d(center+.41*Z+end*X*(length*.43)+Y*(sign*width*.38),.038,.021,SILVER,Z,n=12)
            for a,r,h,m in [(.265,.30,.14,STEEL),(.18,.27,.06,SILVER),(.108,.242,.10,BLACK),
                            (.055,.24,.026,GOLD),(.026,.218,.048,STEEL)]:
                d(s*a*X,r,h,m,bore=.152)
            surface = d(.009*s*X,.151,.018,'violet' if laser else 'rubber',role='optic')
            if laser:
                b(center+X*.57+Z*.43,(.39,.52,.025),'warn',.012)
                d(center+X*.57+Z*.45,.17,.016,BLACK,Z,n=3,bevel=0)
                d(center+X*.57+Z*.46,.052,.012,'warn',Z,n=16)
            else:
                d(center+.423*Z-.34*X,.043,.029,'led',Z)
                if k=='apd':
                    for x in (-.31,-.21):
                        b(center+x*X+.31*Y+.426*Z,(.046,.19,.016),GOLD,.003)
                d(center+X*(length/2+.07),.096,.14,GOLD)
                d(center+X*(length/2+.19),.072,.10,BLACK)
                for j in range(4):
                    d(center+X*(length/2+.24+j*.025),.083,.018,STEEL)
        elif k in SPLITTERS or k=='prism':
            self.post(0,.52,height,stage)
            rot=Quaternion(Z,pi/4)
            b(-Z*.48,(1.04,1.04,.105),STEEL,.025,rot)
            reach=.61
            if k=='prism':
                reach=node.get('span',.61*2**.5)/2**.5
                prism=self.solid('Right-angle prism',(0,0,0),
                    [(x,y,z) for z in (-.43,.43) for x,y in [(0,-reach),(reach,0),(0,reach)]],
                    [(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],'glass',bevel=.01,role='optic')
                prism['glass_for']=node['id']
            else:
                b((0,0,0),(.86,.86,.86),'glass',.012,rot,role='optic')
            coating={'prism':'chrome','ppbs':'coating_ppbs','npbs':'coating_npbs'}.get(k,'film')
            surface = b((0,0,0),(.018,2*reach-.014,.852),coating,.003,role='optic')
            edge={'bs':.042,'pbs':.064,'prism':.018,'npbs':.048,'ppbs':.075}[k]
            b(.435*Z,(edge,2*reach-.022,.01),
              {'bs':'rubber','pbs':'blue','prism':STEEL,'ppbs':'brass','npbs':'silver'}[k],.002,role='optic')
            if k in ('ppbs','npbs'):
                for side in (-1,1):
                    b(side*.38*Y+.446*Z,(.126,.074,.022),coating,.004,role='optic')
        elif k=='mirror':
            self.post(-.145,.53,height,stage)
            d(-.16*X,.553,.205,STEEL,bore=.454)
            d(-.043*X,.551,.075,SILVER,bore=.453)
            d(-.007*X,.524,.018,STEEL,bore=.463)
            d(-.265*X,.5,.105,BLACK)
            if proto is None:
                surface=d(-.055*X,.477,.11,'chrome',role='optic')
            else:
                surface = self.place(proto.copy(),-.055*X,Y.rotation_difference(X),'imported')
            for a in (0,tau/3,2*tau/3):
                at=.365*(cos(a)*Z+sin(a)*Y)
                d(at-X*.386,.042,.18,GOLD)
                d(at-X*.484,.086,.10,SILVER,n=16)
                d(at-X*.538,.047,.012,BLACK,n=6)
        elif k in ('bbo','linbo3','yvo4','compensator'):
            self.post(0,.47,height,stage)
            b(-.42*Z,(.64,1,.10),STEEL)
            surface=b((0,0,0),(.37,.86,.74),'crystal_'+k,.012,role='optic')
            if k=='bbo':
                b((0,0,0),(.014,.868,.747),'film',.001,role='optic')
            if k=='compensator':
                for sign in (-1,1):
                    b(sign*.465*Y,(.52,.066,.8),STEEL,.01)
                    d(sign*.465*Y+.41*Z,.05,.06,GOLD,Z)
        elif k=='stop':
            self.post(.31,.406,height,stage)
            for j in range(8):
                d((.04+.075*j)*X,.41,.049,BLACK,bore=.285)
            d(.317*X,.323,.59,'rubber',bore=.259)
            surface=d(.580*X,.281,.038,'rubber',role='optic')
        else:
            self.post(0,.55,height,stage)
            shade='ring_'+k
            # The sleeve reads from the side. Keep the dark bore, silver lip,
            # dial plane and physical aperture in their original positions.
            d((0,0,0),.54,.21,BLACK,bore=.404)
            d((0,0,0),.56,.15,shade,bore=.54,bevel=.004)
            for sign in (-1,1):
                d(sign*.108*X,.562,.033,SILVER,bore=.445)
                d(sign*.13*X,.548,.035,shade,bore=.411)
                d(sign*.151*X,.438,.012,BLACK,bore=.407)
            d(-.565*Y,.078,.12,STEEL,Y)
            d(-.635*Y,.048,.024,BLACK,Y,n=6)
            if k in ('hwp','qwp','polarizer'):
                for i in range(24):
                    a=i*tau/24+radians(node.get('angle',0))
                    tick=b(.15*X+.483*(Z*cos(a)-Y*sin(a)),(.01,.019,.08 if i%6==0 else .036),
                           'warn' if i==0 and 'angle' in node else 'rubber',.002,Quaternion(X,a))
                    if i==0 and 'angle' in node:
                        tick['dial']=node['id']
            surface=d((0,0,0),.414,.058,'film',role='optic')
            if k=='lens':
                for sign in [-1,1]:
                    d(.065*sign*X,.41,.09,'glass',axis=X*sign,tip=.22,role='optic')
        surface['face'] = node['id']
        surface['optic_type'] = k
        if proto is None or k!='mirror':
            surface['finish']=surface.active_material.name
        surface['offset'] = list(surface.location)
        return surface

"""Conservative solid tests on evaluated schematic meshes, in world coordinates."""
from collections import Counter
from math import atan2, pi
from mathutils import Vector

EPS=1e-5


def closed(mesh):
    edges=Counter((a,b) for f in mesh.polygons for a,b in zip(f.vertices, list(f.vertices[1:])+[f.vertices[0]]))
    return bool(edges) and all(n==1 and edges[b,a]==1 for (a,b),n in edges.items())


def convex_core(obj, vertices):
    mesh=obj.data
    if not closed(mesh):
        return None
    center=sum(vertices,Vector())/len(vertices)
    basis=obj.matrix_world.to_3x3()
    if not basis.determinant():
        return None
    normal_matrix=basis.inverted().transposed()
    planes=[]
    for poly in mesh.polygons:
        p=vertices[poly.vertices[0]]
        n=(normal_matrix@poly.normal).normalized()
        if n.dot(center-p)>0:
            n=-n
        if (n.dot(center-p)>=-EPS or any(n.dot(v-p)>EPS for v in vertices)
                or any(abs(n.dot(vertices[i]-p))>EPS for i in poly.vertices)):
            return None
        planes.append((p,n))
    return center,planes


def classify(core, obstacle, vertices, intersects):
    """Called only for overlapping bounds. Do not treat a hollow bore as a solid hull."""
    if core:
        center,planes=core
        if any(all(n.dot(v-p)>=-EPS for v in vertices) for p,n in planes):
            return 'clear'
    if intersects():
        return 'surface'
    if not core or not closed(obstacle.data):
        return 'uncertain'
    if any(all(n.dot(v-p)<-EPS for p,n in planes) for v in vertices):
        return 'inside'
    # No crossing. The core can itself be inside a closed, non-convex solid.
    # Oriented solid angle cancels through holes, unlike a bounding-box test.
    rel=[v-center for v in vertices]
    if any(v.length<=EPS for v in rel):
        return 'uncertain'
    total=0.
    for tri in obstacle.data.loop_triangles:
        a,b,c=(rel[i] for i in tri.vertices)
        den=a.length*b.length*c.length+a.dot(b)*c.length+b.dot(c)*a.length+c.dot(a)*b.length
        total+=2*atan2(a.dot(b.cross(c)),den)
    if abs(total)<1e-3:
        return 'clear'
    return 'enclosed' if abs(abs(total)-4*pi)<1e-3 else 'uncertain'

"""Planar center-ray contract in scene units. No polarization or intensity model."""
import math
import re
from mathutils import Vector as V
from semantics import validate, number

from catalog import KINDS, SPLITTERS, BLOCKS, PLATES, runs
END = {"apd", "detector", "stop", "cut"}
Z = V((0, 0, 1))


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def same(a, b):
    return (a-b).length < .0001


def xy(pair, height=0):
    check(len(pair) == 2 and all(math.isfinite(x) for x in pair), f"Bad XY: {pair}")
    return V((*pair, height))


def segments(data,pos,radius=0):
    """One definition for solving, drawing and rereading shared planar optics."""
    rows=data['rays']
    check(all(isinstance(k,str) and re.fullmatch('[A-Za-z][A-Za-z0-9_-]{0,22}',k)
              for _,k,_,_ in rows),'Invalid or reserved port')
    stops,starts,inside={},{},[]
    for part in data['parts']:
        if 'tracks' not in part:
            continue
        i=part['id']
        scale=number(part.get('scale',1))
        axis=xy(part['axis']).normalized()
        side=Z.cross(axis)
        if part['kind'] in SPLITTERS:
            check(axis.length>.99 and scale>0,'Invalid normal: '+i)
            for key,t in part['tracks'].items():
                offset=number(t['in'])
                check(abs(offset)+2**.5*radius/scale<.59,'Outside splitter film: '+i)
                hit=pos[i]+scale*offset*side
                incident=(number(t.get('face',-1))*axis+number(t['side'])*side).normalized()
                outgoing=incident if t['route']=='T' else incident.reflect(axis)
                stops[t['from']]=(hit,incident)
                starts[i+'.'+key]=(hit,outgoing)
            continue
        check(part['kind'] in BLOCKS,'Unexpected tracks: '+i)
        aperture=number(part['aperture'])
        half=number(part['depth'])/2
        check(axis.length>.99 and aperture>0 and half>0 and scale>0 and radius<.37*scale,'Invalid relay: '+i)
        sources={a+'.'+k for a,k,b,_ in rows if b==i}
        targets={k:c for a,k,b,c in rows if a==i}
        tracks=part.get('tracks')
        check(isinstance(tracks,dict) and tracks and targets.keys()==tracks.keys(),'Track outputs: '+i)
        def point(x,y):
            check(abs(number(y))+radius/scale<aperture,'Outside aperture: '+i)
            return pos[i]+scale*(axis*x+side*y)
        for name,k,t in runs(part):
            check(t['from'] in sources,'Track input: '+i)
            a,b=point(-half,t['in']),point(half,t['out'])
            src=t['from']
            check(src not in stops or same(stops[src][0],a),'Conflicting entrance: '+src)
            stops[src]=(a,axis)
            starts[i+'.'+k]=(b,axis)
            inside.append((i,'~'+name,i,targets[k],a,b))
        check(sources=={t['from'] for _,_,t in runs(part)},'Unmapped entrance: '+i)
    result=[]
    for i,k,j,c in rows:
        ref=i+'.'+k
        check(i in pos and j in pos, 'Unknown endpoint: '+ref)
        a,u=starts.get(ref,(pos[i],None))
        b,v=stops.get(ref,(pos[j],None))
        check((b-a).length>.0001 and all(same((b-a).normalized(),d) for d in (u,v) if d is not None),
              'Port direction: '+ref)
        result.append((i,k,j,c,a,b))
    return result+inside


def solve(data, constraints=None, *, coverage=None):
    nodes, edges = data['parts'], data['rays']
    pos, kinds, axes, ports, sizes = {}, {}, {}, {}, {}
    height = data.get("height", 1.25)
    for node in nodes:
        i, k = node['id'], node['kind']
        check(re.fullmatch('[A-Za-z][A-Za-z0-9_-]{0,22}', i) and i not in pos, f"Invalid/duplicate ID: {i}")
        check(k in KINDS, f"Unsupported part: {k}")
        kinds[i], pos[i] = k, xy(node['at'], height)
        s = sizes[i] = float(node.get('scale', 1))
        check(0 < s and height > .75*s, f"Invalid clearance: {i}")
        for j in pos:
            if j != i:
                check((pos[j]-pos[i]).length > .61*(sizes[j]+s), f"Part clearance: {j}/{i}")
    ins = {i: [] for i in pos}
    outs = {i: {} for i in pos}
    arrivals={i:[] for i in pos}
    relays={n['id']:n for n in nodes if n['kind'] in BLOCKS}
    for i,key,j,color,start,end in segments(data,pos):
        if key.startswith('~'):
            continue
        check(i in pos and j in pos and i != j and color in data['channels'], f"Bad edge {i}:{key}->{j}")
        check(key not in outs[i], f"Port reused: {i}:{key}")
        d = (end-start).normalized()
        arrivals[j].append(i+'.'+key)
        ins[j].append(d)
        outs[i][key] = d
        ports[i+'.'+key] = j
        for q in pos.keys() - {i,j}:
            if q in relays:
                # Segment vs oriented clear rectangle: separating axes are
                # the two local axes and the line normal, not a center radius.
                r=relays[q]
                u=xy(r['axis']).normalized()
                v=Z.cross(u)
                x,y=u*(sizes[q]*r['depth']/2),v*(sizes[q]*r['aperture'])
                mid,half=(start+end)/2-pos[q],(end-start)/2
                check(any(abs(mid.dot(n))+1e-5>=abs(half.dot(n))+abs(x.dot(n))+abs(y.dot(n))
                          for n in (u,v,Z.cross(d))),f'Unlisted relay intercept: {i}->{j} crosses {q}')
                continue
            t = (pos[q]-start).dot(d)
            if 0 < t < (end-start).length:
                check((start+t*d-pos[q]).length > .48*sizes[q], f"Unlisted intercept: {i}->{j} crosses {q}")
    for key, target in data.get("expected", {}).items():
        check(ports.get(key) == target, f"Source mismatch: {key} must lead to {target}")
    for node in nodes:
        i, k = node['id'], node['kind']
        inc, out = ins[i], outs[i]
        err = f"Wrong ports or direction: {i}"
        if k in BLOCKS or (k in SPLITTERS and 'tracks' in node):
            axis=xy(node['axis']).normalized()
        elif k == 'laser':
            check(not inc and set(out) == {'out'}, err)
            axis = out['out']
        else:
            check(len(inc) == 1 or (k in SPLITTERS and len(inc) == 2), err)
            if 'primary' in node:
                check(node['primary'] in arrivals[i],'Unknown primary: '+i)
                if arrivals[i].index(node['primary']):
                    inc=inc[::-1]
            d = inc[0]
            axis = d
            if k in END:
                check(not out, err)
            elif k == 'mirror' or k == 'prism':
                check(set(out) == {'R'}, err)
                axis = (out['R']-d).normalized()
                check(axis.dot(d) < -.15 and same(d.reflect(axis), out['R']), err)
                if k == 'prism':
                    check(abs(d.dot(out['R'])) < .0001, err)
            elif k in SPLITTERS:
                if 'omit' in node:
                    missing=node['omit']
                    check(len(inc)==1 and missing in ('T','R') and set(out)=={'T','R'}-{missing},err)
                    if missing=='R':
                        check('axis' in node, 'Need explicit splitter normal: '+i)
                        out['R']=d.reflect(xy(node['axis']).normalized())
                    else:
                        out['T']=d
                check(set(out) == {'T','R'} and same(d, out['T']) and abs(out['R'].dot(d)) < .0001, err)
                axis = (out['R']-d).normalized()
                if len(inc) == 2:
                    check(same(inc[1], out['R']) and same(inc[1].reflect(axis), out['T']), err)
            else:
                check('out' in out and same(d, out['out']), err)
                check(set(out) == {'out'} or (k == 'bbo' and set(out) <= {'out','pairA','pairB'}), err)
        if 'axis' in node:
            check(same(axis, xy(node['axis']).normalized()), "Specified axis conflicts: "+i)
        axes[i] = axis
    try:
        result=validate(data,constraints,audit=coverage)
        # An illuminated housing does not feed every lane inside it.
        follow={p:[] for p in ports}
        for node in nodes:
            i=node['id']
            if 'tracks' in node:
                for _,key,t in runs(node):
                    follow[t['from']].append(i+'.'+key)
            else:
                for src in arrivals[i]:
                    follow[src].extend(i+'.'+k for k in outs[i] if i+'.'+k in ports)
        pending=[i+'.out' for i,k in kinds.items() if k=='laser']
        reached=set()
        while pending:
            port=pending.pop()
            if port not in reached:
                reached.add(port)
                pending.extend(follow[port])
        check(reached and reached==ports.keys(),
              'No source or disconnected component/track: '+str(sorted(ports.keys()-reached)))
    except (ValueError, KeyError, TypeError, AttributeError, IndexError) as exc:
        if coverage is not None:
            coverage.update(status='FAIL',error=str(exc))
        raise
    if coverage is not None:
        coverage.update(result)
    return pos, axes, ports

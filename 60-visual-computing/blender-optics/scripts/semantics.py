"""Independent source checks. No bpy, expression evaluation, artwork conventions or I/O on import."""
import hashlib
import json
import math
import re
import sys
from pathlib import Path
from coverage_fields import compare

SECTIONS = ('ports','parts','paths','settings','labels','unique_labels','channels',
            'roles','wavelength_nm','transitions','zones','bodies','reference_inputs',
            'omissions','tracks','facts','relations')


def require(value, message):
    if not value:
        raise ValueError(message)


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'Duplicate JSON key: '+key)
        result[key] = value
    return result


def read_source(path):
    if path is None:
        return None, None
    raw = Path(path).read_bytes()
    source = json.loads(raw.decode('utf-8-sig'), object_pairs_hook=unique)
    require(isinstance(source, dict), 'Expected an external constraint object')
    return source, hashlib.sha256(raw).hexdigest()


def number(v):
    require(type(v) in (int, float) and math.isfinite(v), f'Invalid scalar: {v}')
    return v


def degrees(value, unit):
    require(unit in ('deg','rad'), 'Specify deg or rad')
    return number(value) if unit == 'deg' else number(math.degrees(number(value)))


def within_angle(actual, target, tolerance, unit):
    # Preserve exact equality for fixed degrees. Allow only representation error
    # at a converted or inclusive boundary, not a relative scientific tolerance.
    if not tolerance and unit == 'deg':
        return actual == target
    rounding = math.ulp(actual) + math.ulp(target) + math.ulp(tolerance)
    return abs(actual-target) <= tolerance + rounding


def caption(node):
    label = node.get('label', node['id'])
    if 'angle' in node:
        label = (label+'  '+str(node['angle'])+'°').strip()
    return label


def instance(text):
    # Normalize index digits only for identity comparisons, never for formula readback.
    return ' '.join(text.translate(str.maketrans('₀₁₂₃₄₅₆₇₈₉','0123456789')).split())


def binding(node):
    """Explicit numeric evaluation, not an arbitrary formula interpreter."""
    expr = node.get('setting')
    if 'setting' in node:
        require(isinstance(expr,str) and expr.strip(), 'Empty symbolic setting')
    angle = number(node['angle']) if 'angle' in node else None
    values = node.get('bindings')
    if 'bindings' not in node and (not expr or angle is None):
        return
    key = node['id']
    require(expr and angle is not None and isinstance(values,dict),
            'Explicit bindings required to fix a symbol: '+key)
    match = re.fullmatch(r'\s*([^\W\d]\w*)\s*(?:/\s*(\d+(?:\.\d+)?))?\s*',expr)
    require(match and set(values)=={match[1]}, 'Unsupported or missing binding: '+key)
    divisor = float(match[2] or 1)
    require(divisor>0 and math.isfinite(divisor) and
            math.isclose(number(values[match[1]])/divisor, angle, rel_tol=0, abs_tol=1e-6),
            'Inconsistent symbol value: '+key)


def validate(data, source=None, *, audit=None):
    report={} if audit is None else audit
    report.clear()
    try:
        return _validate(data,source,report)
    except (ValueError,KeyError,TypeError,IndexError,AttributeError) as exc:
        report.update(status='FAIL',error=str(exc))
        raise


def _validate(data, source, summary):
    parts = {p['id']:p for p in data['parts']}
    require(len(parts)==len(data['parts']), 'Duplicate ID')
    ports, channels, bodies, incoming = {}, {}, {}, {}
    for i, port, j, channel in data['rays']:
        key = i+'.'+port
        require(key not in ports and i in parts and j in parts and channel in data['channels'],
                'Unknown or repeated ray: '+key)
        ports[key], channels[key] = j, channel
        incoming.setdefault(j,[]).append(key)
    for i,p in parts.items():
        binding(p)
        if 'body' in p and p['kind']=='prism':
            require(isinstance(p['body'],str) and p['body'].strip(), 'Empty prism body ID')
            bodies.setdefault(p['body'],[]).append(i)
    for name, ids in bodies.items():
        require(len(ids)==2, 'Declare exactly two prism turns: '+name)
        a,b=ids
        require(ports.get(a+'.R')==b or ports.get(b+'.R')==a, 'Disconnected prism: '+name)
        distance=math.dist(parts[a]['at'],parts[b]['at'])
        for i in ids:
            p=parts[i]
            require('span' in p and math.isclose(number(p['span'])*number(p.get('scale',1)),
                    distance,rel_tol=1e-5,abs_tol=1e-5), 'Mated prism span: '+i)
    meta=data.get('beam_info',{})
    require(isinstance(meta,dict) and set(meta)<=ports.keys(),'Unknown beam_info port')
    for port, info in meta.items():
        require(isinstance(info,dict) and set(info)<={'role','wavelength_nm'}, 'Bad beam_info: '+port)
        if 'wavelength_nm' in info:
            require(number(info['wavelength_nm'])>0,'Invalid wavelength: '+port)
        if 'role' in info:
            require(isinstance(info['role'],str) and info['role'].strip(),'Invalid role: '+port)
    dual={i for i,v in incoming.items() if len(v)==2 and parts[i]['kind'] in ('bs','pbs')}
    critical={i for i,p in parts.items() if 'angle' in p or 'setting' in p
              or p['kind'] in ('linbo3','yvo4','bbo')}
    primary={}
    omitted={}
    tracks={}
    for i,p in parts.items():
        if 'primary' in p:
            require(i in dual and p['primary'] in incoming[i],'Bad primary input: '+i)
        if i in dual:
            primary[i]=p.get('primary',incoming[i][0])
        if 'omit' in p:
            port=p['omit']
            require(p['kind'] in ('bs','pbs') and port in ('T','R') and i+'.'+port not in ports,
                    'Invalid omitted branch: '+i)
            omitted[i+'.'+port]='omitted'
        if p['kind']=='cut':
            omitted[i+'.end']='cut'
        if 'tracks' in p:
            require(p['kind']=='relay' and isinstance(p['tracks'],dict),'Tracks need a relay: '+i)
            tracks.update({i+'.'+k:v for k,v in p['tracks'].items()})
    facts=data.get('facts',{})
    require(isinstance(facts,dict),'Expected facts object')
    actual=dict(ports=ports,parts={i:p['kind'] for i,p in parts.items()},channels=channels,
                roles={k:m['role'] for k,m in meta.items() if 'role' in m},
                wavelength_nm={k:m['wavelength_nm'] for k,m in meta.items() if 'wavelength_nm' in m},
                settings={i:p for i,p in parts.items() if 'angle' in p or 'setting' in p},
                reference_inputs=primary,tracks=tracks,omissions=omitted,facts=facts)
    summary.update(status='UNVERIFIED',coverage={},not_checked=list(SECTIONS),
                   mated_prisms=bodies,unverified={})
    if source is not None:
        require(type(source.get('version')) is int and source['version']==1 and
            isinstance(source.get('source'),str) and source['source'].strip(),
            'External constraints require version 1 and a source locator')
    source=source or {}
    summary['unknown']={k:sorted(ports.keys()-actual[k].keys()) for k in ('roles','wavelength_nm')}
    summary['unknown']['settings']=sorted(i for i,p in parts.items()
        if p['kind'] in ('hwp','qwp','polarizer') and i not in actual['settings'])
    if source:
        summary['source']=source['source']
    extra=set(source)-set(SECTIONS)-{'version','source','strict'}
    require(not extra, f'Unknown constraint keys: {extra}')
    for field in SECTIONS:
        if field not in source:
            continue
        rules = source[field]
        require(isinstance(rules,list if field in ('paths','unique_labels','transitions','relations') else dict)
                and rules, 'Empty or invalid section: '+field)
        summary['coverage'][field]=list(rules) if isinstance(rules,dict) else len(rules)
        summary['not_checked'].remove(field)
    for name,ids in source.get('bodies',{}).items():
        require(isinstance(ids,list) and name in bodies and sorted(bodies[name])==sorted(ids),
                'Prism membership: '+name)
    def follows(a,b):
        # Sharing a node is insufficient: an exit can belong to another track.
        j=b.split('.',1)[0]
        return ports[a]==j and (parts[j]['kind']!='relay' or tracks[b]['from']==a)
    for route in source.get('paths',[]):
        require(set(route)=={'nodes','allow'} and isinstance(route['allow'],list),'Invalid route')
        ids=route['nodes']
        require(isinstance(ids,list) and ids and all(i in parts for i in ids),'Unknown path node')
        previous=None
        for i,j in zip(ids,ids[1:]):
            possible=[key for key,target in ports.items() if target==j and key.startswith(i+'.')
                      and (previous is None or any(follows(a,key) for a in previous))]
            require(possible,f'Path gap {i}->{j}')
            previous=possible
        kinds=[parts[i]['kind'] for i in ids]
        require(kinds in route['allow'],f'Wrong sequence {ids}: {kinds}')
    def setting_check(i,spec):
        require(i in parts and isinstance(spec,dict) and
                not set(spec)-{'symbol','bindings','unit','values','tolerance'}, 'Invalid setting: '+i)
        p=parts[i]
        require('symbol' in spec or 'values' in spec,'Empty setting: '+i)
        if 'symbol' in spec:
            require('setting' in p and spec['symbol']==p['setting'],'Wrong expression: '+i)
            if 'bindings' not in spec:
                require('angle' not in p and set(spec)=={'symbol'},'Needs free symbol: '+i)
            else:
                require(isinstance(spec['bindings'],dict) and 'bindings' in p,'Missing assignment: '+i)
                for value in spec['bindings'].values():
                    number(value)
                require(spec['bindings']==p['bindings'],'Changed assignment: '+i)
        else:
            require('bindings' not in spec and 'setting' not in p,'Expected fixed parameter: '+i)
        if 'values' in spec:
            unit=spec.get('unit')
            tol=degrees(spec.get('tolerance',0),unit)
            require(tol>=0 and isinstance(spec['values'],list),'Invalid range: '+i)
            allowed=[degrees(v,unit) for v in spec['values']]
            require('angle' in p and any(within_angle(p['angle'],v,tol,unit) for v in allowed),'Angle: '+i)
        else:
            require(not {'unit','tolerance'}.intersection(spec),'Range without values: '+i)
    compare(actual,source,data.get('illustrative',{}),setting_check,summary)
    require(not summary['extra'].get('omissions'),'Omission or cut requires independent evidence')
    summary['unverified']['labels']=sorted(critical-source.get('labels',{}).keys())
    summary['scope']='partial' if any(summary['unverified'].values()) else 'listed fields only'
    if not source:
        return summary
    for i, choices in source.get('labels',{}).items():
        require(i in parts and isinstance(choices,list) and choices and
                instance(caption(parts[i])) in [instance(x) for x in choices], 'Caption: '+i)
    for ids in source.get('unique_labels',[]):
        require(isinstance(ids,list) and ids and all(i in parts for i in ids),'Invalid label scope')
        names=[instance(parts[i].get('label',i)) for i in ids]
        require(all(names) and len(names)==len(set(names)), f'Nonunique instance label: {ids}')
    for rule in source.get('transitions',[]):
        require(set(rule)=={'from','to','allow'},'Invalid transition')
        a,b=rule['from'],rule['to']
        require(a in ports and b in ports and follows(a,b),'Transition not adjacent')
        require(not {a,b}.intersection(summary['illustrative'].get('roles',[])),
                f'Illustrative role cannot verify transition {a} -> {b}')
        pair=[meta.get(k,{}).get('role') for k in [a,b]]
        require(all(pair) and isinstance(rule['allow'],list) and pair in rule['allow'],
                f'Role transition {a} -> {b}: {pair}')
    zones={}
    for name,rule in source.get('zones',{}).items():
        require(set(rule)<={'include','exclude','basis'} and rule.get('basis')=='center',
                'Only explicit center membership supported: '+name)
        matches=[z['bounds'] for z in data.get('zones',[]) if z['label']==name]
        require(len(matches)==1,'Missing or ambiguous zone: '+name)
        x,y,u,v=map(number,matches[0])
        require(x<u and y<v,'Reversed bounds: '+name)
        inside={i for i,p in parts.items() if x<=p['at'][0]<=u and y<=p['at'][1]<=v}
        require(rule.get('include') or rule.get('exclude'),'Empty zone rule')
        for k in ('include','exclude'):
            ids=rule.get(k,[])
            require(isinstance(ids,list) and set(ids)<=parts.keys(), 'Unknown zone member: '+name)
            bad=set(ids)-inside if k=='include' else set(ids)&inside
            require(not bad,f'Zone {name} {k}: {sorted(bad)}')
        zones[name]=sorted(inside)
    summary['centers']=zones
    if summary['coverage'] or summary['strict']:
        summary['status']='PASS'
    return summary


if __name__=='__main__':
    import argparse
    cli=argparse.ArgumentParser(description='Batch semantics only; no geometry, render or scene verification.')
    cli.add_argument('layouts',nargs='+',type=Path)
    cli.add_argument('--constraints',type=Path)
    args=cli.parse_args()
    rules,stamp=read_source(args.constraints)
    failed=False
    for layout in args.layouts:
        result={}
        try:
            validate(json.loads(layout.read_text(encoding='utf-8-sig'),object_pairs_hook=unique),rules,audit=result)
        except (ValueError,KeyError,TypeError,AttributeError,IndexError) as exc:
            result.update(status='FAIL',error=str(exc))
            failed=True
        print(json.dumps(dict(layout=layout.name,constraints_sha256=stamp,**result),ensure_ascii=False))
    sys.exit(int(failed))

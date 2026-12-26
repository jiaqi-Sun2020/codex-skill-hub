"""Field-scoped evidence comparison. No evaluation or unit inference."""
import math
import operator
from decimal import Decimal

OPS={'lt':operator.lt,'le':operator.le,'eq':operator.eq,'ge':operator.ge,'gt':operator.gt}


def check(ok,reason):
    if not ok:
        raise ValueError(reason)


def scalar(value):
    return type(value) in (float,int) and math.isfinite(value)


def quantity(x):
    return (isinstance(x,dict) and set(x)=={'value','unit'} and scalar(x['value'])
            and isinstance(x['unit'],str) and bool(x['unit'].strip()))


def equal(a,b):
    if isinstance(a,dict):
        return isinstance(b,dict) and a.keys()==b.keys() and all(equal(v,b[k]) for k,v in a.items())
    if isinstance(a,list):
        return isinstance(b,list) and len(a)==len(b) and all(equal(x,y) for x,y in zip(a,b))
    if scalar(a):
        return scalar(b) and a==b
    return type(a) is type(b) and a==b and isinstance(a,(str,bool))


def fact_matches(actual,spec):
    if isinstance(spec,dict) and 'one_of' in spec:
        check(set(spec)=={'one_of'} and isinstance(spec['one_of'],list),'Invalid enumeration')
        return any(equal(actual,v) for v in spec['one_of'])
    if isinstance(spec,dict) and 'tolerance' in spec:
        if not (quantity(actual) and set(spec)=={'unit','value','tolerance'} and
                actual['unit']==spec['unit'] and scalar(spec['value']) and scalar(spec['tolerance'])):
            return False
        # Compare the declared decimal interval without a global epsilon.
        value,center,tol=(Decimal(str(v)) for v in
                          (actual['value'],spec['value'],spec['tolerance']))
        return abs(value-center)<=tol
    return equal(actual,spec)


def compare(actual,source,illustrative,setting_check,report):
    strict=source.get('strict',[])
    check(isinstance(strict,list) and all(isinstance(k,str) and k in actual for k in strict)
          and len(strict)==len(set(strict)),'Unknown or repeated strict field')
    check(isinstance(illustrative,dict) and illustrative.keys()<=actual.keys(),'Invalid illustrative fields')
    report.update(missing={},extra={},mismatch={},illustrative={},matched={},strict=strict)
    errors=[]
    for field,values in actual.items():
        expected=source.get(field,{})
        marked=illustrative.get(field,[])
        check(isinstance(marked,list) and all(isinstance(k,str) and k in values for k in marked)
              and not set(marked).intersection(expected),'Illustrative values cannot be evidence: '+field)
        if marked:
            report['illustrative'][field]=sorted(marked)
        absent=sorted(expected.keys()-values.keys())
        extra=sorted(values.keys()-expected.keys())
        report['unverified'][field]=extra
        if absent:
            report['missing'][field]=absent
            k=absent[0]
            errors.append(f'{field} {k}: need {expected[k]}; got None')
        if extra:
            report['extra'][field]=extra
            if field in strict:
                errors.append(f'Unexpected {field}: {extra}')
        for k in sorted(expected.keys() & values.keys()):
            v=expected[k]
            try:
                if field=='settings':
                    setting_check(k,v)
                elif field=='facts':
                    check(fact_matches(values[k],v),'Fact mismatch: '+k)
                elif field=='reference_inputs':
                    check(values[k]==v,'Reference input '+k+': primary differs')
                else:
                    check(equal(values[k],v),f'{field} {k}: need {v}; got {values[k]}')
            except ValueError as exc:
                errors.append(str(exc))
                report['mismatch'].setdefault(field,[]).append(k)
            else:
                report['matched'].setdefault(field,[]).append(k)
    for rule in source.get('relations',[]):
        check(isinstance(rule,dict) and set(rule)=={'left','op','right'} and rule['op'] in OPS,
              'Invalid relation')
        a,b=rule['left'],rule['right']
        x,y=(actual['facts'].get(k) for k in (a,b))
        if not (quantity(x) and quantity(y) and x['unit']==y['unit']
                and not {a,b}.intersection(illustrative.get('facts',[]))
                and OPS[rule['op']](x['value'],y['value'])):
            report['mismatch'].setdefault('relations',[]).append(rule)
            errors.append('Missing, incompatible or false relation: '+a+' / '+b)
    if errors:
        raise ValueError('; '.join(errors))

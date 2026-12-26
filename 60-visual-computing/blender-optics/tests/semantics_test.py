"""Portable examples for the fast gate. No Blender, file writes or personal assets."""
import json
import math
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from semantics import read_source, unique, validate


class SourceChecks(unittest.TestCase):
    def setUp(self):
        self.d=json.loads((ROOT/'examples/splitter.json').read_text(encoding='utf8'))
        self.key,_=read_source(ROOT/'examples/splitter.constraints.json')

    def test_no_key(self):
        self.assertEqual(validate(self.d)['status'],'UNVERIFIED')
        self.assertEqual(validate(self.d,self.key)['status'],'PASS')
        self.assertIn('roles',validate(self.d,self.key)['not_checked'])

    def test_drift_together(self):
        self.d['expected']['S.T']=self.d['rays'][1][2]='D2'
        with self.assertRaisesRegex(ValueError,'ports S.T'):
            validate(self.d,self.key)

    def test_scope(self):
        del self.key['labels']
        self.d['parts'][3]['label']='D2'
        with self.assertRaisesRegex(ValueError,'Nonunique'):
            validate(self.d,self.key)
        self.key['unique_labels']=[['D1'],['D2']]
        validate(self.d,self.key)

    def test_order(self):
        self.key['paths']=[dict(nodes=['S','D2'],allow=[['bs','apd']])]
        with self.assertRaisesRegex(ValueError,'Path gap'):
            validate(self.d,self.key)

    def test_centers(self):
        self.d['zones']=[dict(label='A',bounds=[-1,-1,2,2])]
        self.key['zones']={'A':dict(basis='center',include=['S'],exclude=['D1'])}
        validate(self.d,self.key)
        self.d['zones'][0]['bounds'][2]=5
        with self.assertRaisesRegex(ValueError,'exclude'):
            validate(self.d,self.key)

    def test_transition_not_color(self):
        self.key['transitions']=[{'from':'L.out','to':'S.T','allow':[['input','outgoing']]}]
        self.d['beam_info']={'L.out':{'role':'input'},'S.T':{'role':'outgoing'}}
        validate(self.d,self.key)
        self.d['beam_info']['S.T']['role']='input'
        with self.assertRaisesRegex(ValueError,'Role transition'):
            validate(self.d,self.key)

    def test_transition_needs_nonillustrative_endpoints(self):
        self.key['transitions']=[dict(allow=[['input','sample']], **{'from':'L.out','to':'S.T'})]
        self.d['beam_info']={k:dict(role=r) for k,r in
                             [('L.out','input'),('S.T','sample'),('S.R','other')]}
        for ports in (['L.out'],['S.T'],['L.out','S.T']):
            self.d['illustrative']={'roles':ports}
            with self.subTest(ports=ports), self.assertRaisesRegex(ValueError,'Illustrative'):
                validate(self.d,self.key)
        self.d['illustrative']={'roles':['S.R']}
        self.assertEqual(validate(self.d,self.key)['status'],'PASS')

    def test_free_then_assigned(self):
        self.d['parts'].append(dict(id='Plate',kind='hwp',at=[2,0],setting='α/2'))
        self.d['rays'][1][2]=self.key['ports']['S.T']=self.d['expected']['S.T']='Plate'
        self.d['rays'].append(['Plate','out','D1','straight'])
        self.key['settings']={'Plate':{'symbol':'α/2'}}
        validate(self.d,self.key)
        p=self.d['parts'][-1]
        p.update(angle=45)
        with self.assertRaisesRegex(ValueError,'bindings'):
            validate(self.d,self.key)
        p.update(bindings={'α':90})
        with self.assertRaisesRegex(ValueError,'free symbol'):
            validate(self.d,self.key)
        self.key['settings']['Plate'].update(bindings={'α':90},unit='rad',values=[math.pi/4])
        validate(self.d,self.key)
        p['angle']=30
        with self.assertRaisesRegex(ValueError,'Inconsistent symbol'):
            validate(self.d,self.key)

    def test_unknown_section(self):
        self.key['setting']={}
        with self.assertRaisesRegex(ValueError,'Unknown constraint'):
            validate(self.d,self.key)
        with self.assertRaisesRegex(ValueError,'Duplicate JSON'):
            json.loads('{"id":1,"id":2}',object_pairs_hook=unique)

    def test_dual_reference(self):
        self.d['parts'].append(dict(id='Other',kind='laser',at=[0,-4]))
        self.d['rays'].append(['Other','out','S','in'])
        self.assertEqual(validate(self.d,self.key)['unverified']['reference_inputs'],['S'])
        self.key['reference_inputs']={'S':'L.out'}
        self.assertFalse(validate(self.d,self.key)['unverified']['reference_inputs'])
        self.d['rays'].reverse()
        with self.assertRaisesRegex(ValueError,'Reference input'):
            validate(self.d,self.key)

    def test_numeric_boundary(self):
        p=dict(id='Plate',kind='hwp',at=[2,0],angle=45.1,label='Plate')
        self.d['parts'].append(p)
        self.d['rays'][1][2]=self.key['ports']['S.T']=self.d['expected']['S.T']='Plate'
        self.d['rays'].append(['Plate','out','D1','straight'])
        self.key['settings']={'Plate':dict(values=[45],unit='deg',tolerance=.1)}
        self.assertIn('Plate',validate(self.d,self.key)['unverified']['labels'])
        p['angle']=45.10001
        with self.assertRaisesRegex(ValueError,'Angle:'):
            validate(self.d,self.key)
        p['angle']=30
        self.key['settings']['Plate']=dict(values=[math.pi/6],unit='rad')
        validate(self.d,self.key)
        p.update(angle=1,setting='x',bindings={'x':1})
        self.key['settings']['Plate']=dict(symbol='x',bindings={'x':True})
        with self.assertRaisesRegex(ValueError,'Invalid scalar'):
            validate(self.d,self.key)


class ScopedEvidence(unittest.TestCase):
    def setUp(self):
        self.d=json.loads((ROOT/'examples/relay.json').read_text(encoding='utf8'))
        self.key,_=read_source(ROOT/'examples/relay.constraints.json')

    def test_partial_does_not_certify_an_extra(self):
        self.d['beam_info']={'Glass.hi':dict(role='aux',wavelength_nm=590)}
        self.key.pop('strict')
        self.d['illustrative']={'roles':['Glass.hi']}
        r=validate(self.d,self.key)
        self.assertEqual(r['scope'],'partial')
        self.assertEqual(r['illustrative']['roles'],['Glass.hi'])
        self.assertEqual(r['unverified']['wavelength_nm'],['Glass.hi'])
        self.key['roles']={'Glass.hi':'aux'}
        with self.assertRaisesRegex(ValueError,'Illustrative'):
            validate(self.d,self.key)

    def test_extra_and_wrong_and_missing(self):
        self.d['beam_info']={'Glass.lo':dict(wavelength_nm=590,role='signal')}
        self.key['wavelength_nm']={'Glass.mid':602}
        self.key['roles']={'Glass.lo':'reference'}
        audit={}
        with self.assertRaisesRegex(ValueError,'Unexpected wavelength'):
            validate(self.d,self.key,audit=audit)
        self.assertEqual(audit['missing'],{'wavelength_nm':['Glass.mid']})
        self.assertEqual(audit['mismatch'],{'roles':['Glass.lo']})
        self.assertEqual(audit['extra']['wavelength_nm'],['Glass.lo'])
        self.d.pop('beam_info')
        validate(self.d,audit=audit)
        self.assertEqual(audit['status'],'UNVERIFIED')
        self.assertNotIn('error',audit)

    def test_added_port_part_and_setting(self):
        self.d['parts'].append(dict(id='More',kind='hwp',angle=17))
        self.d['rays'].append(['West','R','More','mint'])
        audit={}
        with self.assertRaisesRegex(ValueError,'Unexpected ports'):
            validate(self.d,self.key,audit=audit)
        for k in ('ports','settings','parts'):
            self.assertIn(k,audit['extra'])

    def test_tracks_are_not_a_crossbar(self):
        path=dict(nodes=['Alpha','Glass','West'],allow=[['laser','relay','detector']])
        self.key['paths']=[path]
        validate(self.d,self.key)
        path['nodes'][-1]='East'
        with self.assertRaisesRegex(ValueError,'Path gap'):
            validate(self.d,self.key)

    def test_transitions_respect_tracks(self):
        self.d['beam_info']={k:{'role':'line'} for k in ['Gamma.out','Glass.hi','Glass.mid']}
        self.key['roles']={k:'line' for k in ['Gamma.out','Glass.hi','Glass.mid']}
        trip={'from':'Gamma.out','to':'Glass.hi','allow':[['line','line']]}
        self.key['transitions']=[trip]
        validate(self.d,self.key)
        trip['to']='Glass.mid'
        with self.assertRaisesRegex(ValueError,'not adjacent'):
            validate(self.d,self.key)

    def test_units_and_relation(self):
        self.d['facts']['gap']['value']=1.005
        validate(self.d,self.key)
        self.d['facts']['gap']['unit']='cm'
        with self.assertRaisesRegex(ValueError,'incompatible'):
            validate(self.d,self.key)
        self.d['facts']['gap']={'value':9,'unit':'mm'}
        del self.key['facts']['gap']
        self.key.pop('strict')
        with self.assertRaisesRegex(ValueError,'false relation'):
            validate(self.d,self.key)

    def test_fact_interval_includes_decimal_endpoints(self):
        gap=self.d['facts']['gap']
        for v in (.99,1,1.01):
            gap['value']=v
            with self.subTest(value=v):
                self.assertEqual(validate(self.d,self.key)['status'],'PASS')
        for v in (math.nextafter(.99,0),math.nextafter(1.01,2)):
            gap['value']=v
            with self.assertRaisesRegex(ValueError,'Fact mismatch'):
                validate(self.d,self.key)
        self.key['facts']['gap']['tolerance']=0
        gap['value']=math.nextafter(1,2)
        with self.assertRaisesRegex(ValueError,'Fact mismatch'):
            validate(self.d,self.key)

    def test_enumeration_mapping_count(self):
        self.key['facts'].update(route={'a':['red','blue']},count=1)
        self.d['facts'].update(route={'a':['red','blue']},count=1,draw='overview')
        validate(self.d,self.key)
        for k,v in [('count',True),('route',{'a':['blue','red']}),('draw','other')]:
            old=self.d['facts'][k]
            self.d['facts'][k]=v
            with self.assertRaisesRegex(ValueError,'Fact mismatch: '+k):
                validate(self.d,self.key)
            self.d['facts'][k]=old

    def test_scope_names(self):
        for bad in [['angles'],['ports','ports'],'parts']:
            self.key['strict']=bad
            with self.assertRaisesRegex(ValueError,'strict field'):
                validate(self.d,self.key)


class SharedOptics(unittest.TestCase):
    def sample(self,name='shared'):
        data=json.loads((ROOT/'examples'/(name+'.json')).read_text(encoding='utf8'))
        source,_=read_source(ROOT/'examples'/(name+'.constraints.json'))
        self.assertEqual(validate(data,source)['status'],'PASS')
        return data,source,{p['id']:p for p in data['parts']}

    def test_display_channels_independent_of_color_and_role(self):
        for name,a,b in [('shared','Tap.T','Tap.R'),('incidence','Mix.T','Mix.R')]:
            d,c,_=self.sample(name)
            rows={r[0]+'.'+r[1]:r for r in d['rays']}
            d['channels'][rows[a][3]]='#C67110'
            validate(d,c)
            rows[a][3],rows[b][3]=rows[b][3],rows[a][3]
            with self.assertRaisesRegex(ValueError,'channels'):
                validate(d,c)

    def test_named_optics_and_unverified_caption(self):
        for name,i in [('shared','Trim'),('shared','Join'),('shared','Tap'),
                       ('incidence','Face'),('incidence','Mix')]:
            d,c,n=self.sample(name)
            n[i]['label']='Different'
            with self.assertRaisesRegex(ValueError,'Caption'):
                validate(d,c)
            del c['labels'][i]
            self.assertIn(i,validate(d,c)['unverified']['labels'])

    def test_explicit_default_face(self):
        d,c,n=self.sample('incidence')
        route=n['Face']['tracks']['turn']
        key=c['tracks']['Face.turn']
        for explicit,implicit in [(route,key),(key,route)]:
            explicit['face']=-1
            validate(d,c)
            self.assertNotIn('face',implicit)
            for bad in (1,False,0):
                explicit['face']=bad
                with self.assertRaises(ValueError):
                    validate(d,c)
            del explicit['face']

    def test_function_only(self):
        for name,part,wrong in [('relay','Glass','ppbs'),('shared','Tap','pbs')]:
            d,c,n=self.sample(name)
            n[part]['function']=wrong
            with self.assertRaisesRegex(ValueError,'Function conflicts'):
                validate(d,c)

    def test_identity_and_parameters(self):
        for part,change in [('Plate',dict(kind='qwp_array',function='qwp_array')),
                            ('Tap',dict(kind='npbs',function='npbs',ratio=.7)),
                            ('Tap',dict(loss=.04)),('Tap',dict(ratio={'H':.25,'V':.7})),
                            ('Trim',dict(material='invented')),('Fan',dict(displacement={'a':.62,'b':-.62})),
                            ('Plate',dict(angle=0)),('Plate',dict(setting='φ'))]:
            with self.subTest(change=change):
                d,c,n=self.sample()
                n[part].update(change)
                with self.assertRaises(ValueError):
                    validate(d,c)

    def test_one_body_per_shared_optic(self):
        for name,part in [('shared','Plate'),('incidence','Face')]:
            d,c,n=self.sample(name)
            d['parts'].append(dict(n[part],id='Other'))
            with self.assertRaises(ValueError):
                validate(d,c)

    def test_rewired_split_needs_new_evidence(self):
        # Keep both routes internally consistent. Only the independent source
        # distinguishes two separate mounts from two spots on one optic.
        for part,exit in [('Rail','down'),('Face','turn')]:
            d,c,n=self.sample('incidence')
            lane=n[part]['tracks'].pop(exit)
            d['parts'].append(dict(n[part],id='Other',tracks={exit:lane}))
            for row in d['rays']:
                if row[0]+'.'+row[1]==lane['from']:
                    row[2]='Other'
                if row[:2]==[part,exit]:
                    row[0]='Other'
            if part=='Rail':
                n['Face']['tracks']['turn']['from']='Other.down'
            omissions=dict(c['omissions'])
            if part=='Face':
                omissions['Other.turn.T']=omissions.pop('Face.turn.T')
            partial=dict(version=1,source='Only graphic omissions known',
                         omissions=omissions,notices=c['notices'])
            self.assertEqual(validate(d,partial)['scope'],'partial')
            with self.assertRaisesRegex(ValueError,'Unexpected parts'):
                validate(d,c)

    def test_common_exit(self):
        d,c,n=self.sample()
        d['rays'].reverse()
        d['parts'].reverse()
        validate(d,c)
        del n['Join']['tracks']['out']['also']
        with self.assertRaisesRegex(ValueError,'Unmapped entrance'):
            validate(d,c)

    def test_evidence_for_omission(self):
        d,c,n=self.sample('incidence')
        del c['omissions']['Face.turn.T']
        with self.assertRaisesRegex(ValueError,'omission'):
            validate(d,c)

    def test_setting_and_terminals(self):
        for part,change in [('Rail',dict(angle=18)),('Beyond',dict(kind='stop')),
                            ('Face',dict(stage=False)),('Beyond',dict(notice=None))]:
            d,c,n=self.sample('incidence')
            n[part].update(change)
            with self.assertRaises(ValueError):
                validate(d,c)
        d,c,n=self.sample('incidence')
        d['rays']=[[a,k,{'North':'End','End':'North'}.get(b,b),ch] for a,k,b,ch in d['rays']]
        with self.assertRaisesRegex(ValueError,'ports'):
            validate(d,c)

    def test_missing_or_unsupported_evidence(self):
        d,c,n=self.sample()
        with self.assertRaisesRegex(ValueError,'independent evidence'):
            validate(d)
        del n['Plate']['notice']
        self.assertEqual(validate(d)['status'],'UNVERIFIED')
        d,c,n=self.sample()
        d['beam_info']['Tap.R']['role']='readout'
        with self.assertRaisesRegex(ValueError,'roles'):
            validate(d,c)
        d,c,n=self.sample()
        d['parts'].remove(n['Plate'])
        with self.assertRaises(ValueError):
            validate(d,c)


if __name__=='__main__':
    unittest.main()

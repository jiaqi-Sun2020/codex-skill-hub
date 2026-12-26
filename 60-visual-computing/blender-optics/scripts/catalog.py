"""Native schematic families. No source facts, bpy or rendering dependencies."""
SPLITTERS = {'bs','pbs','npbs','ppbs'}
PLATES = {'hwp_array','qwp_array'}
BLOCKS = {'relay','bd'} | PLATES
NEW = {'bd','ppbs','npbs','compensator'} | PLATES
KINDS = set("laser mirror bs pbs lens hwp qwp polarizer prism bbo linbo3 yvo4 filter apd detector stop relay cut".split()) | NEW
NAMES = {'hwp_array':'Shared HWP', 'qwp_array':'Shared QWP', 'compensator':'Compensator',
         'linbo3':'LiNbO₃','yvo4':'YVO₄','stop':'Beam stop'}
STANDARD = 'scientific_v2'


def runs(part):
    """One outgoing key can collect several explicit arrivals (BD only)."""
    for key,t in part['tracks'].items():
        yield key, key, t
        for j,entry in enumerate(t.get('also',[]),1):
            yield key+'.'+str(j), key, dict(entry,out=t['out'])


def specification(p):
    # A source may independently pin a complete declared specification.
    return {k:p[k] for k in ('stage','depth','aperture','ratio','material','loss','displacement')
            if k in p}

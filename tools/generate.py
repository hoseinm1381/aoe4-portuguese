"""Generate the editor inputs locally. Do not commit exported ReferenceAttributes."""
from buildings import *
import texts
import hashlib,json
def bind():
    for key in B:
        part=ext(building(key),'ui_ext')
        for k,value in zip(('screen_name','extra_text','help_text'),B[key]):
            if part.find(f"locstring[@name='{k}']") is None:
                ET.SubElement(part,'locstring',name=k,value=loc(value),mod=GUID,overrideParent='True')
    for civ in ['hre','tem','mal']:
        for base in ['ram_3','siege_tower_3']:
            link('ebps','unit_'+base+'_'+civ,base)
    # Hardpoint actors have their own EBP identities independent of the unit.
    for root in list(created.values()):
        for n in root.iter('instance_reference'):
            path=n.get('value','')
            if path.startswith('ebps\\races\\') and path.split('\\')[-1].startswith('wpn_') and n.get('name')!='parent_pbg':
                stem='pt_'+path.split('\\')[-1]
                single(clone('ebps',path,stem))
                MAP[path]=ref('ebps',stem)
    remap()
    catalog()
    texts.write()
def export():
    dest=ASSETS/'attrib/instances'
    ids=ROOT/'tools/ids.json'
    known=json.loads(ids.read_text()) if ids.exists() else {}
    for (cat,stem),r in sorted(created.items()):
        key=ref(cat,stem)
        if key not in known:known[key]=max(known.values(),default=1073741824)+1
        pbg=r.find("uniqueid[@name='pbgid']")
        assert pbg is not None,key
        pbg.set('value',str(known[key]))
        for n in r.iter('instance_reference'):
            v=n.get('value','')
            if n.get('mod')==GUID:assert v in {ref(*k) for k in created},(key,v)
            if v.startswith(('ebps\\','sbps\\')):
                assert '\\english\\' not in v and not v.endswith('_eng'),(key,v)
        r.set('description','Portuguese | '+stem[3:].replace('_',' '))
        ET.indent(r,space='\t')
        path=dest/(key+'.xml')
        path.parent.mkdir(exist_ok=True,parents=True)
        path.write_bytes(ET.tostring(r,encoding='utf-8')+b'\n')
    assert len(known)==len(set(known.values()))
    ids.write_text(json.dumps(known,indent=2,sort_keys=True)+'\n')
    print('Portuguese instances:',len(created))
if __name__=='__main__':
    roster()
    technologies()
    ability_data()
    set_units()
    units.montante(native)
    buildings()
    bind()
    export()


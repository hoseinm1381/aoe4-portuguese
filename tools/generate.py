"""Generate the editor inputs locally. Do not commit exported ReferenceAttributes."""
from buildings import *
from defenses import fort_ranges, fort_upgrades
from dock import dock
import texts
import hashlib,json
def bind():
    # The shared core warship silently inherits English mount EBPs. Keep the
    # native hardpoint identities, but source both sides from common actors.
    hull=single(clone('ebps','unit_naval_combat_warship_4','pt_warship_base'))
    for node in ext(hull,'combat_ext').iter('instance_reference'):
        value=node.get('value','')
        if node.get('name')=='ebp' and '\\english\\' in value:
            side=value.split('_cannon_')[-1].removesuffix('_eng')
            node.set('value',resolve('ebps','wpn_range_naval_waship_cannon_'+side))
    for ship in ('pt_war_nau_3','pt_naval_combat_warship_4'):
        parent=created['ebps',ship].find("instance_reference[@name='parent_pbg']")
        parent.attrib.update(value=ref('ebps','pt_warship_base'),mod=GUID)
    for key in B:
        part=ext(building(key),'ui_ext')
        for k,value in zip(('screen_name','extra_text','help_text'),B[key]):
            if part.find(f"locstring[@name='{k}']") is None:
                texts.bind_label(ET.SubElement(part,'locstring',name=k),value)
    for civ in ['hre','tem','mal']:
        for base in ['ram_3','siege_tower_3']:
            link('ebps','unit_'+base+'_'+civ,base)
    fort_ranges(native)
    # Hardpoint actors have their own EBP identities independent of the unit.
    for root in list(created.values()):
        for n in root.iter('instance_reference'):
            path=n.get('value','')
            if path.startswith('ebps\\') and path.split('\\')[-1].startswith(('wpn_','unit_siege_cart','projectile_')) and n.get('name')!='parent_pbg':
                stem='pt_'+path.split('\\')[-1]
                single(clone('ebps',path,stem))
                MAP[path]=ref('ebps',stem)
    dock()
    from info_cards import info_cards
    info_cards()
    from building_selection import building_selection
    building_selection()
    from influence import building_tooltips
    building_tooltips(native)
    # Like Persia, resolve the private flag through the squad's own icon
    # namespace. Include the Palmela copies made after the regular units.
    from progression import squad_info
    for (kind, stem), squad in created.items():
        if kind == 'sbps':
            info = squad_info(squad)
            flag = info.find("file[@name='flag_icon_override']")
            if flag is None:
                flag = ET.SubElement(info, 'file', name='flag_icon_override')
            flag.attrib.update(value='pt_five_shields', overrideParent='True')
    remap()
    catalog()
    texts.write()
def export():
    dest=ASSETS/'attrib/instances'
    ids=ROOT/'tools/ids.json'
    known=json.loads(ids.read_text()) if ids.exists() else {}
    from info_cards import RETIRED
    for name in RETIRED:
        stem = 'pt_info_' + name
        key = ref('abilities', stem)
        old = dest / (key + '.xml')
        if old.is_file():
            assert ('abilities', stem) not in created
            assert old.resolve().parent == (dest / 'abilities' / 'portuguese').resolve()
            assert ET.parse(old).find("uniqueid[@name='pbgid']").get('value') == str(known[key])
            old.unlink()
    # Do not repack retired generated actors on incremental builds. Reserve
    # their IDs and verify ownership before removing any old editor input.
    retired=['pt_monteiro_dagger','pt_wpn_range_naval_springald_left_fre',
        'pt_wpn_range_naval_springald_right_fre']+[f'{base}_tier_{i}' for base in
        ('pt_feitoria','pt_aveiro') for i in range(1,4)]
    for stem in retired:
        assert ('ebps',stem) not in created
        key=ref('ebps',stem)
        old=dest/(key+'.xml')
        if old.is_file():
            assert old.resolve().parent==(dest/'ebps'/'portuguese').resolve()
            assert ET.parse(old).find("uniqueid[@name='pbgid']").get('value')==str(known[key])
            old.unlink()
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
    fort_upgrades(native)
    ability_data()
    set_units()
    from appearance import appearance
    appearance()
    units.montante(native)
    buildings()
    building_identity()
    from capacity import capacity
    capacity()
    montante_tiers()
    from palmela import palmela_choices
    palmela_choices()
    from influence import influence
    influence(native)
    bind()
    export()


"""Audit authored references and official parent chains against the installed game."""
from pathlib import Path
import sys, json, csv
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from native import *
from units import ROSTER
base=ASSETS/'attrib/instances'
local={str(p.relative_to(base).with_suffix('')).replace('/','\\'):ET.parse(p).getroot() for p in base.rglob('*.xml')}
registry=json.loads((ROOT/'tools/ids.json').read_text())
known=set()
parents=set()
canonical=lambda s:s.split('\\')[-1]
for path,root in local.items():
    num=int(root.find('uniqueid[@name="pbgid"]').get('value'))
    assert num==registry[path] and num not in known,path
    known.add(num)
    for table in root.iter('list'):
        ids=[v.get('List.ItemID') for v in table if v.get('List.ItemID')]
        assert len(ids)==len(set(ids)),(path,table.get('name'))
    for v in root.iter('instance_reference'):
        dest=v.get('value','')
        if not dest:continue
        if v.get('mod'):
            assert v.get('mod')==GUID and dest in local,(path,dest)
        else:
            assert dest in records,(path,dest)
            if dest.startswith(('ebps\\','sbps\\')):
                assert v.get('name')=='parent_pbg',(path,dest)
                for source in lineage(dest.split('\\')[0],dest):
                    parents.add(source.find("uniqueid[@name='pbgid']").get('value'))
                    for e in source.iter('instance_reference'):
                        target=e.get('value','')
                        if target.startswith(('ebps\\','sbps\\')):
                            assert '\\english\\' not in target and not target.endswith('_eng'),(path,target)
        assert not dest.endswith(('market_passive_gold_generation_fre','inspired_infantry_hre','town_center_production_age1_fre')),path
def value(t,key):
    return float(t.find(f".//*[@name='{key}']").get('value'))
for name,(_,cost,_,first,tiers) in ROSTER.items():
    for i,tier in enumerate(tiers,first):
        actor=local[ref('ebps',f'pt_{name}_{i}')]
        assert value(ext(actor,'health_ext'),'hitpoints')==tier[0],name
        time=ext(actor,'cost_ext').find('group[@name="time_cost"]')
        assert tuple(value(time,x) for x in ('food','wood','gold','time_seconds'))==cost,name
        if i>first and name!='ordenanca':
            tech=local[ref('upgrade',f'pt_upgrade_{name}_{i}')]
            actual=tuple(value(tech.find('.//group[@name="time_cost"]'),x) for x in ('food','wood','gold','time_seconds'))
            expected=(50,0,125,30) if i==3 else (300,0,700,60) if first==2 else (0,150,350,30) if name=='organ_gun' else (150,0,350,30)
            assert actual==expected,(name,actual)
for name in ('aveiro','alcobaca'):
    schema=local[ref('statemodel_schema',f'pt_{name}_schema')]
    props={v.get('value') for v in schema.iter('enum')}
    assert 'landmark_active' in props and ({'Relic_Count','Relic_Capacity'} if name=='alcobaca' else {'total_resources_deposited','population_cap_increase'})<=props
for stem,age,model in [('palmela',2,'chateau_rouge'),('sintra',3,'grande_universite')]:
    b=local[ref('ebps','pt_'+stem)]
    parent=b.find("instance_reference[@name='parent_pbg']").get('value')
    assert parent==resolve('ebps',f'building_wonder_age{age}'),stem
    actor=ext(b,'entity_blueprint_ext')
    assert actor.find("bool[@name='is_visible_in_game']").get('value')=='True',stem
    animator=actor.find("instance_reference[@name='animator_attachments']").get('value')
    assert animator==rf'attachments\attachment_lists\races\core\buildings\building_wonder_age{age}',stem
    assert load('attachments',animator).find("group/file[@name='parent_animator']").get('value').endswith(r'\layout_landmark'),stem
    tiers=ext(b,'tier_ext').find("list[@name='tier_group_list']")
    assert tiers.get('overrideParent')=='True',stem
    art=tiers[0].find("group/instance_reference[@name='attachments']").get('value')
    assert load('attachments',art).find("group//file[@name='stamp']").get('value')==rf'art\stamps\civ_french\fre_wonder_{model}',stem
    assert ext(b,'building_presentation_ext').find("file[@name='construction_stamp']").get('value')==rf'art\stamps\scaffolding\french\fre_{model}',stem
    construction=ext(b,'construction_ext')
    if construction is None:construction=ext(load('ebps',parent),'construction_ext')
    callback=construction.find(".//string[@name='while_construction_complete_entity_state_tree_ref']")
    assert callback.get('value')==r'building_construction_complete\buildings\landmark_construction_complete',stem
    assert construction.find("bool[@name='query_weapon_for_range_ui']").get('value')==str(stem=='palmela'),stem
with (ASSETS/'locdb/Portuguese_en.csv').open(encoding='utf-8-sig',newline='') as stream:
    messages={row[0]:row[-1] for row in csv.reader(stream) if row}
def requirement_message(rule):
    label=rule.find("locstring[@name='ui_name']")
    assert label.get('mod')==GUID and label.get('value')!='0'
    return messages[label.get('value')]
forts=('pt_feitoria','pt_aveiro')
expected_blockers={'pt_capital',*forts}|{f'{stem}_tier_{i}' for stem in forts for i in (1,2,3)}
for stem in forts:
    for tier in range(4):
        name=f'{stem}_tier_{tier}' if tier else stem
        b=deepcopy(local[ref('ebps',name)])
        assert value(ext(b,'hold_ext'),'num_slots')==8,name
        if stem=='pt_feitoria':
            cap=ext(b,'requirement_ext').find("list[@name='requirement_table']")[0]
            assert cap.find("instance_reference[@name='upgrade_name']").get('value')==ref('upgrade','pt_cap_reached'),name
            assert cap.find("enum[@name='reason']").get('value')=='usage',name
            assert cap.find("bool[@name='is_present']").get('value')=='False',name
            assert 'Feitoria build limit' in requirement_message(cap),name
        slots=ext(b,'combat_ext').find("list[@name='hardpoints']")
        assert len(slots)==11 and slots.get('overrideParent')=='True',name
        for i,slot in enumerate(slots,1):
            actor=slot.find(".//instance_reference[@name='ebp']")
            suffix='_garrison_non_capital_additional_tc' if i<=8 else ''
            assert actor.get('value')==ref('ebps','pt_wpn_range_town_center_arrows'+suffix),(name,i)
            init=slot.find("bool[@name='initialize_weapons_on_creation']")
            assert init.get('value')==str(8<i<=8+tier),(name,i)
            init.set('value','False')
        checks=ext(b,'construction_ext').find("group[@name='placement_requirements']/list[@name='requirements']")
        assert len(checks)==len(expected_blockers) and checks.get('overrideParent')=='True',name
        blockers=set()
        for rule in checks:
            assert rule.get('List.ItemID') and rule.get('value')==r'requirements\required_not',name
            assert value(rule,'outer_radius')==32 and value(rule,'inner_radius')==0,name
            assert rule.find(".//enum[@name='ownership_type']").get('value')=='self',name
            blocker=canonical(rule.find(".//instance_reference[@name='is_entity_pbg']").get('value'))
            label={'pt_capital':'Capital Town Center','pt_aveiro':'Aveiro Saltworks','pt_feitoria':'Feitoria'}[blocker.split('_tier_')[0]]
            message=requirement_message(rule)
            assert '8 tiles' in message and label in message,(name,blocker,message)
            blockers.add(blocker)
        assert blockers==expected_blockers,(name,blockers)
        # Apart from ID, generated description and unlocked arrows, the
        # landmark, queue, garrison, costs and all other fields must match.
        b.attrib.pop('description')
        b.remove(b.find("uniqueid[@name='pbgid']"))
        if not tier:
            original=ET.tostring(b)
        else:
            assert ET.tostring(b)==original,name
print('Verified all eight Feitoria and Aveiro blueprints, arrow tiers and placement blockers.')
from progression import GRID,TRAIN,TECH
def check_key(row):
    coords=row.find("group[@name='ui_position']")
    key=GRID[int(value(coords,'ui_position_row'))-1][int(value(coords,'ui_position_column'))-1]
    binding=row.find("instance_reference[@name='hotkey_binding']").get('value')
    assert binding and load('hotkeys',binding).find(".//*[@name='combo_primary']").get('value')==key,binding
mapped=set()
for path,root in local.items():
    for item in root.findall(".//group[@name='spawn_item']"):
        node=item.find("instance_reference[@name='squad']")
        if node is None:continue
        squad=canonical(node.get('value',''))
        if squad.startswith('pt_') and squad[3:].rsplit('_',1)[0] in TRAIN:
            check_key(item)
            mapped.add(squad)
assert len(mapped)==17,mapped
for name in TECH:
    if name not in TRAIN:check_key(local[ref('upgrade','pt_'+name)].find('group'))
for name,(column,active) in dict(vow_of_the_order=(1,True),anchored_broadside=(1,True),
        bell_of_the_feitoria=(2,True),healing_strike=(2,False),feitoria_influence=(3,False)).items():
    bag=local[ref('abilities','pt_'+name)].find('group')
    assert (value(bag,'ui_position_row'),value(bag,'ui_position_column'))==(1,column)
    if active:
        check_key(bag)
        assert bag.find("enum[@name='ui_group_cast_type']").get('value')=='multi'
        assert all(n.get('value')=='union' for n in bag.findall(".//enum[@name='ui_combine_type']"))
    else:
        assert bag.find("enum[@name='activation']").get('value')=='always_on'
        assert value(bag,'range')==(8 if name=='healing_strike' else 24)
for stem in expected_blockers-{'pt_capital'}:
    b=local[ref('ebps',stem)]
    assert value(ext(b,'district_generator_ext'),'range_metres')==8
    assert any(i.get('value')==ref('abilities','pt_feitoria_influence') for i in ext(b,'ability_ext').iter('instance_reference'))
print('Verified grid hotkeys, ability positions, group cast flags and influence sources.')
for name in ('mill','mining_camp','lumber_camp'):
    assert ext(local[ref('ebps','pt_'+name)],'cost_ext') is None
montante=local[ref('upgrade','pt_montante')]
slots=montante.findall(".//group[@name='ui_position']")
assert slots and all((value(slot,'ui_position_row'),value(slot,'ui_position_column'))==(3,2) for slot in slots)
for producer in ('barracks','guimaraes'):
    building=local[ref('ebps','pt_'+producer)]
    assert any(node.get('value')==ref('upgrade','pt_montante') for node in building.iter('instance_reference'))
    for age in (3,4):
        squad=ref('sbps','pt_manatarms_'+str(age))
        spawn=next(row for row in building.findall(".//group[@name='spawn_item']") if row.find("instance_reference[@name='squad']").get('value')==squad)
        assert value(spawn.find("group[@name='ui_position']"),'ui_position_column')==2
print('Montante verified under Man-at-Arms in both Barracks and Guimaraes Armory')
print('Checked',len(local),'local instances and',len(parents),'official ancestors, prices, ages, gates and landmark state.')


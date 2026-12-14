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
smith=local[ref('ebps','pt_blacksmith')]
parent=smith.find("instance_reference[@name='parent_pbg']").get('value')
assert parent==resolve('ebps','building_tech_unit_infantry')
assert ext(smith,'upgrade_ext') is None
assert ext(smith,'construction_ext').find("group[@name='on_construction_complete_state_tree_refs']") is None
core=load('ebps',parent)
assert ext(core,'construction_ext').find(".//string[@name='while_construction_complete_entity_state_tree_ref']").get('value')==r'building_construction_complete\buildings\blacksmith_construction_complete'
melee=[]
for suffix,age in zip(('i','ii','iii'),('feudal_age','castle_age','imperial_age')):
    path=resolve('upgrade','upgrade_melee_damage_'+suffix)
    assert any(x.get('value')==path for x in ext(core,'upgrade_ext').iter('instance_reference'))
    bag=load('upgrade',path).find('group')
    requirements={v.get('value') for v in bag.findall(".//instance_reference[@name='upgrade_name']")}
    assert set(melee+[resolve('upgrade',age)])<=requirements
    cost=bag.find(".//group[@name='time_cost']")
    assert value(cost,'time_seconds')==60 and value(cost,'gold')>0
    melee.append(path)
print('Verified native Blacksmith completion and paid melee research across ages II-IV.')
abbey=local[ref('ebps','pt_alcobaca')]
assert ext(abbey,'construction_ext') is None
assert ext(abbey,'health_ext').find(".//*[@name='death_action_tree']").get('value').endswith(r'\common_landmark_with_relic_shared_death')
assert ext(abbey,'ui_ext').find("string[@name='selection_datatemplate']").get('value')=='MonasterySelectionDataTemplate'
assert ext(abbey,'building_presentation_ext').find("file[@name='construction_stamp']").get('value').endswith(r'\hre_bamberg_cathedral')
assert ext(abbey,'tier_ext').find(".//instance_reference[@name='attachments']").get('value').endswith(r'\wonder_age2_bamberg_cathedral_hre')
types={x.get('value') for x in ext(abbey,'type_ext').find("list[@name='unit_type_list']")}
assert {'monastery','relic_dropoff','select_all_monastery','production_building','landmark','age2_landmark2'}<=types
assert 'military_only_production' not in types
assert {x.get('value') for x in ext(abbey,'interactive_object_ext').findall(".//enum[@name='interaction_type']")}=={'construct','repair','deposit_relic'}
row,=ext(abbey,'spawner_ext').find("list[@name='spawn_items']")
assert not row.get('List.ParentItemID') and value(row,'number_to_spawn')==1
assert row.find("instance_reference[@name='squad']").get('value')==ref('sbps','pt_monk_3')
assert value(row,'ui_position_row')==value(row,'ui_position_column')==1
assert row.find("instance_reference[@name='hotkey_binding']").get('value').endswith(r'\produce_monk')
schema=local[ref('statemodel_schema','pt_alcobaca_schema')]
floats={n.find('enum').get('value'):value(n,'default') for n in schema.findall(".//template_reference[@name='float']")}
assert (floats['Relic_Count'],floats['Relic_Capacity'],floats['relic_gold_generation_multiplier'])==(0,3,1)
print('Verified Alcobaca Monk, relic targeting, capacity, destruction and landmark art.')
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
timings = dict(ordenanca=('cooldown',.75), monteiro=('cooldown',.25),
               frontier_rider=('reload',1.125), knight_of_christ=('cooldown',1),
               espingardeiro=('reload',1.375), war_nau=('reload',3.625),
               organ_gun=('reload',3.875))
tested=0
for name,(kind,seconds) in timings.items():
    first,tiers=ROSTER[name][3:]
    for age in range(first,first+len(tiers)):
        extra=['_ai'] if name=='war_nau' else []
        if name=='frontier_rider':
            extra=['_incendiary']+(['_building'] if age<4 else [])
        for suffix in ['']+extra:
            key=ref('weapon',f'pt_{name}_{age}{suffix}')
            bag=local[key].find('group')
            timer=bag.find(f"group[@name='{kind}']/group[@name='duration']")
            expected=3.625 if name=='organ_gun' and age==4 else seconds
            assert value(timer,'min')==value(timer,'max')==expected,key
            if name=='frontier_rider':
                assert value(bag.find("group[@name='fire']"),'wind_up')==.375,key
            tested+=1
assert tested==23
print('Verified recovery timing on 17 unit tiers and six alternate attacks.')
for age in range(2,5):
    throw=local[ref('weapon',f'pt_monteiro_{age}_throw')].find('group')
    damage=throw.find("group[@name='damage']")
    assert value(damage,'min')==value(damage,'max')==10+3*(age-2)
    assert value(throw,'base_damage_modifier')==15+3*(age-2)
    for prefix in ('pt_', 'pt_reward_'):
        key=f'{prefix}monteiro_{age}'
        actor=local[ref('ebps',key)]
        for item in (actor,local[ref('sbps',key)]):
            assert not any('spearwall' in n.get('value','') or '_brace' in n.get('value','') for n in item.iter()),key
        looks=[canonical(x.get('value')) for x in ext(actor,'tier_ext').findall(".//instance_reference[@name='attachments']")]
        assert looks==[f'serjeant_{i}_tem' for i in range(age,5)],(key,looks)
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
castle=local[ref('ebps','pt_palmela')]
assert value(ext(castle,'health_ext'),'hitpoints')==4000
assert value(ext(castle,'hold_ext'),'num_slots')==15
assert ext(castle,'hold_ext').find("template_reference[@name='on_loaded_squad_action_tree']/state_tree_node").get('value')==r'building_hold_events\garrison_keep'
actions=ext(castle,'action_apply_ext')
assert actions.get('List.ParentItemID')==ext(load('ebps','building_wonder_age2'),'action_apply_ext').get('List.ItemID')
assert actions.find('list/group').get('List.ListAction')=='Append'
assert actions.find('list/group/string').get('value')==r'building_action_apply\buildings\keep_action_apply'
slots=ext(castle,'combat_ext').find("list[@name='hardpoints']")
standard=ext(load('ebps','building_defense_keep'),'combat_ext').find("list[@name='hardpoints']")
assert len(slots)==len(standard)==27
for i,(slot,donor) in enumerate(zip(slots,standard),1):
    actor=slot.find(".//instance_reference[@name='ebp']").get('value')
    original=canonical(donor.find(".//instance_reference[@name='ebp']").get('value'))
    assert actor==(ref('ebps','pt_'+original) if original else ''),i
    assert slot.find("bool[@name='initialize_weapons_on_creation']").get('value')==str(i in (1,6,7)),i
upgrades=ext(castle,'upgrade_ext')
assert value(upgrades,'number_of_standard_slots')==-1
offered=[item.get('value') for item in upgrades.find("list[@name='standard_upgrades']")]
assert offered==[resolve('upgrade','upgrade_keep_'+kind) for kind in ('springald','cannon')]
for col,(path,age) in enumerate(zip(offered,('castle_age','imperial_age')),1):
    bag=load('upgrade',path).find('group')
    check_key(bag)
    assert (value(bag,'ui_position_row'),value(bag,'ui_position_column'))==(1,col)
    assert bag.find(".//template_reference[@name='on_action_tree']/state_tree_node").get('value')=='upgrade_keep\\'+canonical(path)
    requirements=bag.find("list[@name='requirements']")
    assert {v.get('value') for v in requirements.iter('instance_reference')}=={path,'upgrade\\dev\\ages\\'+age}
choices=[n.get('value') for n in ext(castle,'ability_ext').iter('instance_reference') if 'pt_reconquista_' in n.get('value','')]
assert len(choices)==5
for col,path in enumerate(choices,1):
    bag=local[path].find('group')
    check_key(bag)
    assert (value(bag,'ui_position_row'),value(bag,'ui_position_column'))==(3,col)
print('Verified Palmela Keep slots, independent Q/W emplacements and five Reconquista commands.')
entries=ext(castle,'spawner_ext').find("list[@name='spawn_items']")
expected={f'pt_reward_{name}_{i}' for name in ('frontier_rider','monteiro','ordenanca','knight_of_christ','espingardeiro')
          for i in range(ROSTER[name][3],5)}
assert len(entries)==len(expected)==14
for item in entries:
    key=canonical(item.find("instance_reference[@name='squad']").get('value'))
    expected.remove(key)
    assert item.find("bool[@name='can_be_cancelled']").get('value')=='False'
    assert value(item,'ui_position_column')==value(item,'ui_position_row')==-1
    squad=local[ref('sbps',key)]
    assert ext(squad,'squad_loadout_ext').find(".//instance_reference[@name='type']").get('value')==ref('ebps',key)
    cost=ext(local[ref('ebps',key)],'cost_ext').find("group[@name='time_cost']")
    assert tuple(value(cost,k) for k in ('food','wood','gold','stone','time_seconds'))==(0,0,0,0,3),key
assert not expected
print('Verified 14 free, hidden Palmela queue items with 3-second training.')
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
sources=expected_blockers-{'pt_capital'}
receivers={'pt_capital','pt_town_center','pt_dock','pt_house','pt_mill','pt_farm',
           'pt_lumber_camp','pt_mining_camp','pt_market','pt_monastery','pt_university',
           'pt_alcobaca','pt_sintra','pt_batalha'}
districts={canonical(path) for path,b in local.items() if path.startswith('ebps\\')
           and ext(b,'district_generator_ext') is not None}
assert districts==sources|receivers,districts^(sources|receivers)
for stem in sorted(districts):
    b=local[ref('ebps',stem)]
    generator=ext(b,'district_generator_ext')
    assert value(generator,'range_metres')==(8 if stem in sources else 0),stem
    assert generator.find("bool[@name='is_root_generator']").get('value')==str(stem in sources),stem
    assert value(generator,'district_palette_id')==1 and value(generator,'generator_value')==0,stem
    assert generator.find("bool[@name='disable_generation_on_spawn']").get('value')=='False',stem
    assert len(generator.find("list[@name='requirements']"))==0,stem
    assert ext(b,'district_bonuses_ext') is None,stem
    if stem in sources:
        assert any(i.get('value')==ref('abilities','pt_feitoria_influence') for i in ext(b,'ability_ext').iter('instance_reference')),stem
print('Verified grid hotkeys, ability positions, group cast flags, 8 influence sources and 14 receivers.')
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


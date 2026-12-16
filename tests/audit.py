"""Audit authored references and official parent chains against the installed game."""
from pathlib import Path
import sys, json, csv, re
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
for name,base_unit,expected in (('pt_scout','unit_scout_1',53),('pt_fishing_boat','unit_naval_fishing_boat_2',45)):
    unit=local[ref('ebps',name)]
    assert unit.find("instance_reference[@name='parent_pbg']").get('value')==resolve('ebps',base_unit)
    standard=ext(load('ebps',base_unit),'sight_ext')
    sight=ext(unit,'sight_ext')
    assert sight.get('List.ParentItemID')==standard.get('List.ItemID')
    package,=sight
    radius,=package
    assert package.get('name')=='sight_package' and radius.get('name')=='outer_radius'
    assert radius.get('overrideParent')=='True'
    assert value(standard,'outer_radius')+12==value(sight,'outer_radius')==expected
    assert ext(local[ref('sbps',name)],'squad_loadout_ext').find(".//instance_reference[@name='type']").get('value')==ref('ebps',name)
base_moving=ext(load('ebps','unit_naval_fishing_boat_2'),'moving_ext')
boat_moving=ext(local[ref('ebps','pt_fishing_boat')],'moving_ext')
assert value(base_moving,'default_speed')*1.25==value(boat_moving,'default_speed')==7.5<=value(base_moving,'max_speed')
assert sum(i.get('value')==ref('sbps','pt_fishing_boat') for i in
           ext(local[ref('ebps','pt_dock')],'spawner_ext').findall(".//instance_reference[@name='squad']"))==1
for producer in ('pt_capital','pt_town_center','pt_stable'):
    assert any(row.get('value')==ref('sbps','pt_scout') for row in
               local[ref('ebps',producer)].findall(".//instance_reference[@name='squad']")),producer
print('Verified Scout and Fishing Boat sight, detection inheritance, producers and boat speed.')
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
schema_ref=ext(abbey,'statemodel_ext').find("instance_reference[@name='schema']")
assert schema_ref.get('value')==resolve('statemodel_schema','landmark_age2_religious') and not schema_ref.get('mod')
composition=load('statemodel_schema',schema_ref.get('value'))
schemas=[item.get('value') for item in composition.find("group/list[@name='sub_schemas']")]
assert schemas==[r'statemodel_schema\buildings\wonder_age2',r'statemodel_schema\buildings\unit_religious']
assert 'landmark_active' in {x.get('value') for x in load('statemodel_schema',schemas[0]).iter('enum')}
schema=load('statemodel_schema',schemas[1])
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
               frontier_rider=('reload',.875), knight_of_christ=('cooldown',1.125),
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
            if name in ('frontier_rider','knight_of_christ'):
                fire={}
                parent=local[key].find("instance_reference[@name='parent_pbg']").get('value')
                for source in (local[key],*lineage('weapon',parent)):
                    for field in source.findall("group/group[@name='fire']/float"):
                        fire.setdefault(field.get('name'),float(field.get('value')))
                cycle=fire['wind_up']+fire['wind_down']+expected+.125
                if name=='knight_of_christ':
                    assert cycle==1.75,(key,cycle)
                else:
                    assert fire['wind_up']==fire['animation_impact_frame_time']==.625,key
                    assert fire['wind_down']==0 and cycle==1.625,key
            tested+=1
assert tested==23
print('Verified recovery timing on 17 unit tiers and six alternate attacks.')
ranged = [r for k,r in local.items() if k.startswith('weapon\\') and
          (canonical(k).startswith(('pt_frontier_rider_', 'pt_espingardeiro_', 'pt_organ_gun_', 'pt_war_nau_'))
           or k.endswith('_throw'))]
assert len(ranged)==17
for weapon in ranged:
    parent=weapon.find("instance_reference[@name='parent_pbg']").get('value')
    for bound in ('min','max'):
        field=f"group/group[@name='cooldown']/group[@name='duration']/float[@name='{bound}']"
        timer=next(x.find(field) for x in (weapon,*lineage('weapon',parent)) if x.find(field) is not None)
        assert float(timer.get('value'))==0,(weapon.get('description'),bound)
print('Verified zero effective cooldown on all 17 ranged variants.')
def combat_attachments(unit):
    return [n.get('value') for n in ext(unit,'combat_ext').findall(".//instance_reference[@name='animator_attachments']")]
for unit,first,stats in (
        ('monteiro',2,[(95,9,9),(115,12,12),(145,15,15)]),
        ('knight_of_christ',3,[(180,19,29),(220,24,34)])):
    for age,(hp,base,charge) in enumerate(stats,first):
        stem=f'{unit}_{age}'
        for prefix in ('pt_', 'pt_reward_'):
            actor=local[ref('ebps',prefix+stem)]
            assert value(ext(actor,'health_ext'),'hitpoints')==hp,stem
            if unit=='knight_of_christ' and prefix=='pt_':
                cost=ext(actor,'cost_ext').find("group[@name='time_cost']")
                assert tuple(value(cost,k) for k in ('food','gold','time_seconds'))==(80,120,30)
            attacks=ext(actor,'combat_ext').findall(".//instance_reference[@name='non_entity_weapon_wrapper_pbg']")
            for suffix,amount in (('',base),('_charge',charge)):
                key=ref('weapon','pt_'+stem+suffix)
                assert any(a.get('value')==key for a in attacks),(stem,key)
                damage=local[key].find("group/group[@name='damage']")
                assert value(damage,'min')==value(damage,'max')==amount,key
print('Verified regular and reward Monteiro and Knight tiers with 1.75s Knight cycles.')
flight_path=ref('ebps','pt_monteiro_javelin_projectile')
flight=local[flight_path]
expected_flight=load('ebps','projectile_javelin')
expected_flight.set('description',flight.get('description'))
expected_flight.find('uniqueid').set('value',flight.find('uniqueid').get('value'))
art_path="instance_reference[@name='animator_attachments']"
flight_art=ext(expected_flight,'entity_blueprint_ext').find(art_path)
flight_art.set('value',resolve('attachments','projectile_javelin_poison'))
# Keep every projectile simulation field, including the original impact action.
assert ET.canonicalize(ET.tostring(flight),strip_text=True)==ET.canonicalize(ET.tostring(expected_flight),strip_text=True)
for age in range(2,5):
    throw=local[ref('weapon',f'pt_monteiro_{age}_throw')].find('group')
    damage=throw.find("group[@name='damage']")
    assert value(damage,'min')==value(damage,'max')==9+3*(age-2)
    assert value(throw,'base_damage_modifier')==15+3*(age-2)
    for prefix in ('pt_', 'pt_reward_'):
        key=f'{prefix}monteiro_{age}'
        actor=local[ref('ebps',key)]
        for item in (actor,local[ref('sbps',key)]):
            assert not any('spearwall' in n.get('value','') or '_brace' in n.get('value','') for n in item.iter()),key
        looks=[canonical(x.get('value')) for x in ext(actor,'tier_ext').findall(".//instance_reference[@name='attachments']")]
        assert looks==[f'spearman_{tier}_tem' for tier in range(age,5)],(key,looks)
        held,=combat_attachments(load('ebps',f'unit_mansa_javelin_{age}_mal'))
        club=resolve('attachments',f'wpn_melee_kanabo_{age}_2handmace_jpn_ha_sen')
        assert combat_attachments(load('ebps',f'unit_kanabo_{age}_jpn_ha_sen')).count(club)==2
        expected={ref('weapon',f'pt_monteiro_{age}'+s):club for s in ('','_charge')}
        expected[ref('weapon',f'pt_monteiro_{age}_throw')]=held
        expected[resolve('weapon','weapon_torch')]=resolve('attachments','wpn_siege_torch_mal')
        hands=ext(actor,'combat_ext').findall(".//template_reference[@name='non_entity_weapon_wrapper']")
        assert len(hands)==len(expected),key
        for hand in hands:
            path=hand.find("instance_reference[@name='non_entity_weapon_wrapper_pbg']").get('value')
            assert hand.find(art_path).get('value')==expected.pop(path),(key,path)
            assert hand.find("string[@name='marker_name_parent']").get('value')=='MetaRig_RArmPalmSocket',key
    assert throw.find("group[@name='projectile']/instance_reference[@name='projectile']").get('value')==flight_path
    mansa=load('weapon',f'weapon_mansa_javelin_{age}')
    original=mansa.find("group/group[@name='projectile']/instance_reference[@name='projectile']").get('value')
    assert ext(load('ebps',original),'entity_blueprint_ext').find(art_path).get('value')==flight_art.get('value')
    for suffix in ('','_charge','_throw'):
        label=local[ref('weapon',f'pt_monteiro_{age}'+suffix)].find("group/locstring[@name='ui_name']")
        assert label.get('mod')==GUID and label.get('value')!='0'
saltworks=local[ref('ebps','pt_aveiro')]
assert saltworks.find("instance_reference[@name='parent_pbg']").get('value')==resolve('ebps','building_wonder_age1')
assert ext(saltworks,'construction_ext').find("group[@name='on_construction_complete_state_tree_refs']") is None
assert saltworks.find(".//*[@name='death_action_tree']").get('value').endswith('common_landmark_shared_death')
schema=local[ref('statemodel_schema','pt_aveiro_schema')]
assert ext(saltworks,'statemodel_ext').find(".//*[@name='schema']").get('value')==ref('statemodel_schema','pt_aveiro_schema')
housing,=schema.findall(".//enum[@value='population_cap_increase']/..")
assert value(housing,'default')==0  # SCAR owns the entire bonus
assert {'landmark_active','total_resources_deposited','population_cap_increase'}<={v.get('value') for v in schema.iter('enum')}
for stem,age,model in [('palmela',2,'chateau_rouge'),('sintra',3,'hohenzollern_castle')]:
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
    civ,prefix=('french','fre') if stem=='palmela' else ('hre','hre')
    assert load('attachments',art).find("group//file[@name='stamp']").get('value')==rf'art\stamps\civ_{civ}\{prefix}_wonder_{model}',stem
    assert ext(b,'building_presentation_ext').find("file[@name='construction_stamp']").get('value')==rf'art\stamps\scaffolding\{civ}\{prefix}_{model}',stem
    construction=ext(b,'construction_ext')
    if construction is None:construction=ext(load('ebps',parent),'construction_ext')
    callback=construction.find(".//string[@name='while_construction_complete_entity_state_tree_ref']")
    callback_name='landmark_keep_construction_complete' if stem=='palmela' else 'landmark_construction_complete'
    assert callback.get('value')==rf'building_construction_complete\buildings\{callback_name}',stem
    assert construction.find("bool[@name='query_weapon_for_range_ui']").get('value')==str(stem=='palmela'),stem
with (ASSETS/'locdb/Portuguese_en.csv').open(encoding='utf-8-sig',newline='') as stream:
    messages={row[0]:row[-1] for row in csv.reader(stream) if row}
for age in (2,3,4):
    for suffix in ('','_charge','_throw'):
        label=local[ref('weapon',f'pt_monteiro_{age}'+suffix)].find("group/locstring[@name='ui_name']")
        assert messages[label.get('value')]==('Javelin' if suffix=='_throw' else 'Two-Handed Club')
def requirement_message(rule):
    label=rule.find("locstring[@name='ui_name']")
    assert label.get('mod')==GUID and label.get('value')!='0'
    return messages[label.get('value')]
forts=('pt_feitoria','pt_aveiro')
expected_blockers={'pt_capital',*forts}
assert not any(canonical(path).startswith(('pt_feitoria_tier_', 'pt_aveiro_tier_', 'pt_allow_base_')) for path in local)
for name in forts:
    b=local[ref('ebps',name)]
    assert value(ext(b,'hold_ext'),'num_slots')==8,name
    commands=ext(b,'ability_ext').find("list[@name='abilities']")
    assert commands.get('overrideParent')=='True',name
    names={canonical(item.get('value')) for item in commands}
    assert {'hold_return_to_work','town_center_town_bell','pt_bell_of_the_feitoria'} <= names,name
    assert ('core_building_scuttle' in names)==(name=='pt_feitoria'),name
    if name=='pt_feitoria':
        actor=ext(b,'entity_blueprint_ext').find("instance_reference[@name='animator_attachments']")
        assert canonical(actor.get('value'))=='building_wonder_age1',name
        assert value(ext(b,'entity_blueprint_ext'),'animator_scale')==100,name
        footprint=ext(b,'site_ext').find("group[@name='footprint_scale']")
        tc=ext(load('ebps','building_town_center'),'site_ext').find("group[@name='footprint_scale']")
        assert [value(footprint,k) for k in ('x','y')]==[value(tc,k) for k in ('x','y')]==[8,8],name
        stamp=ext(b,'building_presentation_ext').find("file[@name='construction_stamp']")
        assert canonical(stamp.get('value'))=='ott_const_land_a_01',name
        groups=ext(b,'tier_ext')
        assert [canonical(v.get('value')) for v in groups.findall(".//instance_reference[@name='attachments']")]==[
            'ott_landmark_a_01','ott_lan_a_01'],name
        assert not any(n.get('value') for n in groups.iter('state_tree_node')),name
        markers=ext(b,'combat_ext').findall(".//list[@name='firing_offset_markers']")
        assert len(markers)==15 and all(len(r)==0 and r.get('overrideParent')=='True' for r in markers),name
        limit,=ext(b,'requirement_ext').find("list[@name='requirement_table']")
        assert limit.get('value')==r'requirements\required_all_in_list'
        assert limit.find("enum[@name='reason']").get('value')=='usage'
        assert requirement_message(limit)=='Feitoria limit reached (+1 per Age, +2 with Royal Charters)'
        assert [x for x in limit.iter('locstring') if x.get('name')=='ui_name' and x.get('value')!='0']==[limit.find("locstring[@name='ui_name']")]
        cap=limit.find("list[@name='requirements']")[0]
        assert cap.find("instance_reference[@name='upgrade_name']").get('value')==ref('upgrade','pt_cap_reached'),name
        assert cap.find("enum[@name='reason']").get('value')=='usage',name
        assert cap.find("bool[@name='is_present']").get('value')=='False',name
    slots=ext(b,'combat_ext').find("list[@name='hardpoints']")
    assert len(slots)==15 and slots.get('overrideParent')=='True',name
    for i,slot in enumerate(slots,1):
        actor=slot.find(".//instance_reference[@name='ebp']")
        suffix='_garrison_non_capital_additional_tc' if i>=8 else ''
        expected='' if 4<=i<=7 else ref('ebps','pt_wpn_range_town_center_arrows'+suffix)
        assert actor.get('value')==expected,(name,i)
        assert slot.find("bool[@name='initialize_weapons_on_creation']").get('value')=='False',(name,i)
    assert ext(b,'hold_ext').find("template_reference[@name='on_loaded_squad_action_tree']/state_tree_node").get('value')==r'building_hold_events\garrison_keep'
    checks=ext(b,'construction_ext').find("group[@name='placement_requirements']/list[@name='requirements']")
    assert len(checks)==len(expected_blockers) and checks.get('overrideParent')=='True',name
    blockers=set()
    for rule in checks:
        assert rule.get('List.ItemID') and rule.get('value')==r'requirements\required_not',name
        assert value(rule,'outer_radius')==40 and value(rule,'inner_radius')==0,name
        assert rule.find(".//enum[@name='ownership_type']").get('value')=='self',name
        blocker=canonical(rule.find(".//instance_reference[@name='is_entity_pbg']").get('value'))
        label={'pt_capital':'Capital Town Center','pt_aveiro':'Aveiro Saltworks','pt_feitoria':'Feitoria'}[blocker]
        message=requirement_message(rule)
        assert '8 tiles' in message and label in message,(name,blocker,message)
        blockers.add(blocker)
    assert blockers==expected_blockers,(name,blockers)

from progression import AGES
from texts import T
fort=local[ref('ebps','pt_feitoria')]
cap_rules=ext(fort,'requirement_ext').find("list[@name='requirement_table']/template_reference/list[@name='requirements']")
charters=ref('upgrade','pt_royal_charters')
gates=((AGES[2],),(AGES[3],),(AGES[4],charters),(charters,),(AGES[4],),())
assert len(cap_rules)==7
for count,(rule,expected) in enumerate(zip(cap_rules[1:],gates,strict=True),1):
    assert rule.get('value')==r'requirements\required_not'
    both,=rule.find("list[@name='requirement_table']")
    assert both.get('value')==r'requirements\required_all_in_list'
    structure,*absent=both.find("list[@name='requirements']")
    for item in (rule,both,structure,*absent):
        assert item.find("enum[@name='reason']").get('value')=='usage'
    assert structure.get('value')==r'requirements\required_structure'
    assert structure.find("instance_reference[@name='structure_name']").get('value')==ref('ebps','pt_feitoria')
    assert value(structure,'required_structure_count')==count
    for key in ('check_team','require_construction_complete','include_child_pbgs','include_parent_pbgs'):
        assert structure.find(f".//bool[@name='{key}']").get('value')=='False'
    for item,path in zip(absent,expected,strict=True):
        assert item.get('value')==r'requirements\required_player_upgrade'
        assert item.find("bool[@name='is_present']").get('value')=='False'
        assert item.find("instance_reference[@name='upgrade_name']").get('value')==path
for suffix,weapon,metres in [('',ref('weapon','pt_fort_arrow'),28),
        ('_garrison_non_capital_additional_tc',resolve('weapon','weapon_town_center_arrows_garrison_non_capital_additional_tc'),24)]:
    path=ref('ebps','pt_wpn_range_town_center_arrows'+suffix)
    assert {canonical(k) for k,v in local.items() if any(n.get('value')==path for n in v.iter('instance_reference'))}=={'pt_feitoria','pt_aveiro'}
    assert ext(local[path],'weapon_ext').find("instance_reference[@name='weapon']").get('value')==weapon
    shot=local[weapon] if weapon in local else load('weapon',weapon)
    assert value(shot.find("group/group[@name='range']"),'max')==metres
for i,kind in enumerate(('naval_arrowslits','outpost_springald','outpost_cannon'),1):
    bag=local[ref('upgrade',f'pt_fort_arrow_{i}')].find('group')
    assert bag.find("enum[@name='owner_type']").get('value')=='self'
    assert all(value(bag.find("group[@name='time_cost']"),key)==0 for key in ('food','wood','gold','stone','time_seconds'))
    assert bag.find("group[@name='state_tree_references']/template_reference[@name='on_action_tree']/state_tree_node").get('value')==r'upgrade_outpost\upgrade_'+kind
print('Verified two forts, 15 dormant slots each, three arrow upgrades, three placement blockers and six native limits.')
for stem,group in [('guimaraes','barracks'),('sintra','university'),('feitoria','pt_feitoria')]:
    ui=ext(local[ref('ebps','pt_'+stem)],'ui_ext')
    assert ui.find("string[@name='selection_group']").get('value')==group
    if stem=='sintra':
        palace=local[ref('ebps','pt_sintra')]
        assert ui.find("enum[@name='selection_method']").get('value')=='mesh_and_footprint'
        assert ui.find("string[@name='selection_datatemplate']").get('value')=='ResearchSelectionDataTemplate'
        assert [x.get('value') for x in ext(palace,'site_ext').find("group[@name='footprint_scale']")]==['8','8']
        options=[x.get('value') for x in ext(palace,'upgrade_ext').iter('instance_reference') if x.get('name')=='upgrade']
        assert len(set(options))==8
        assert all(not load('upgrade',u).findall(".//enum[@value='emplacement_upgrade']") for u in options)
        for flag in ('ghost_enable','use_construction_range_on_selection'):
            assert ui.find(f"*[@name='{flag}']").get('value')==ext(load('ebps','building_wonder_age3'),'ui_ext').find(f"*[@name='{flag}']").get('value')
for stem in ('guimaraes','capital'):
    assert ext(local[ref('ebps','pt_'+stem)],'ui_ext').find("*[@name='district_info']").get('value')==''
assert ext(fort,'ui_ext').find("*[@name='minimap_icon']").get('value')==r'minimap\structure'
labels={v.get('value') for v in ext(fort,'type_ext').find("list[@name='unit_type_list']")}
assert {'resource_drop_off','town_bell_target','defensive_structure'}<=labels
assert not labels.intersection({'town_center','scar_town_center','hq','town_center_non_capital','town_center_or_landmark'})
def check_tags(name,age,tags):
    bag=local[ref('upgrade','pt_'+name)].find('group')
    if age:
        tags.add('scar_'+canonical(AGES[age])+'_upgrade')
        assert AGES[age] in {v.get('value') for v in bag.find("list[@name='requirements']").iter('instance_reference')}
    assert {v.get('value') for v in bag.find("list[@name='upgrade_type']")}==tags,name
for name,(_,_,age,*_) in T.items():
    kind='economic' if name in ('royal_charters','feitoria_trade_routes') else 'military'
    check_tags(name,age,{kind+'_upgrade','scar_'+kind+'_upgrade','scar_nontiered_upgrade'})
for path in local:
    if path.startswith(ref('upgrade','pt_upgrade_')):
        check_tags(canonical(path)[3:],int(path[-1]),{'military_upgrade','scar_unit_upgrade','scar_tiered_upgrade'})
for name in ('ordenanca_ready','cap_reached'):
    check_tags(name,None,set())
from progression import GRID,TRAIN,TECH
def check_key(row):
    coords=row.find("group[@name='ui_position']")
    key=GRID[int(value(coords,'ui_position_row'))-1][int(value(coords,'ui_position_column'))-1]
    binding=row.find("instance_reference[@name='hotkey_binding']").get('value')
    assert binding and load('hotkeys',binding).find(".//*[@name='combo_primary']").get('value')==key,binding
def grid_position(item):
    pos=item.find("group[@name='ui_position']")
    return value(pos,'ui_position_row'),value(pos,'ui_position_column')
for name in ('organ_gun','knight_of_christ'):
    start=local[ref('ebps',f'pt_{name}_3')]
    row=ext(start,'tier_ext').find(".//list[@name='tier_group']")[1]
    if name=='organ_gun':
        assert row.get('List.ListAction')=='Append'
    else:
        assert row.get('List.ParentItemID')=='-1047887819'
    for field,cat in [('entity','ebps'),('squad','sbps')]:
        assert row.find(f"instance_reference[@name='statetree_tier_pgb_upgrade_target_{field}']").get('value')==ref(cat,f'pt_{name}_4')
    assert row.find("instance_reference[@name='statetree_tier_requirements_pbg']").get('value')==ref('upgrade',f'pt_upgrade_{name}_4')
elite=local[ref('upgrade','pt_upgrade_organ_gun_4')].find('group')
assert grid_position(elite)==(2,2)
assert elite.find("instance_reference[@name='ui_menu']").get('value')==resolve('menu','building_siege_upgrade')
check_key(elite)
naval=local[ref('upgrade','pt_nau_broadsides')].find('group')
assert grid_position(naval)==(1,2)
assert naval.find("instance_reference[@name='ui_menu']").get('value')==resolve('menu','building_naval_upgrade')
assert canonical(naval.find("instance_reference[@name='hotkey_binding']").get('value'))=='tech_upgrade_long_guns_fre'
check_key(naval)
passive=local[ref('abilities','pt_fishing_boats')].find('group')
assert passive.find("enum[@name='activation']").get('value')=='always_on'
assert grid_position(passive)==(-1,-1)
assert passive.find("bool[@name='ui_ability_can_display']").get('value')=='True'
assert messages[passive.find(".//locstring[@name='screen_name']").get('value')]=='Atlantic Mariners'
assert not len(passive.find("list[@name='requirements']"))
assert all(not node.get('value') for node in passive.findall(".//*[@name='entity_tree']"))
assert ref('abilities','pt_fishing_boats') in [n.get('value') for n in ext(local[ref('ebps','pt_dock')],'ability_ext').iter('instance_reference')]
dock=local[ref('ebps','pt_dock')]
naval_options=[n.get('value') for n in ext(dock,'upgrade_ext').iter('instance_reference') if n.get('name')=='upgrade' and n.get('value')]
assert naval_options.count(ref('upgrade','pt_nau_broadsides'))==1
for option in naval_options:
    if option in local:continue
    pos=load('upgrade',option).find("group/group[@name='ui_position']")
    if pos is not None and len(pos)==2:
        assert (value(pos,'ui_position_row'),value(pos,'ui_position_column'))!=(1,2),option
ships={canonical(item.find("instance_reference[@name='squad']").get('value')):item
       for item in ext(dock,'spawner_ext').find("list[@name='spawn_items']")}
for name,cell in (('pt_fishing_boat',(1,1)),('pt_naval_combat_ship_3',(2,2))):
    assert grid_position(ships[name])==cell
    check_key(ships[name])
for cat in ('ebps','sbps'):
    ship=local[ref(cat,'pt_naval_combat_ship_3')]
    assert ship.find("instance_reference[@name='parent_pbg']").get('value')==resolve(cat,'unit_naval_combat_ship_2')
    assert all(n.get('value')=='False' for n in ship.findall(".//bool[@name='is_unique_to_race']"))
    if cat=='ebps':
        assert ext(ship,'interactive_object_ext') is None
        assert ext(ship,'cost_ext') is None
        cost=ext(load(cat,'unit_naval_combat_ship_2'),'cost_ext')
        assert [value(cost,k) for k in ('food','wood','gold')]==[110,200,30]
    else:
        assert ship.find(".//locstring[@name='screen_name']").get('value')=='11203538'  # Hulk
print('Verified Dock production, Atlantic Mariners, naval research and standard Springald Ship.')
for producer in ('workshop','foundry'):
    shop=local[ref('ebps','pt_'+producer)]
    rows={canonical(x.find("instance_reference[@name='squad']").get('value')):x for x in ext(shop,'spawner_ext').find("list[@name='spawn_items']")}
    assert grid_position(rows['pt_bombard_4'])==(2,1)
    for age in (3,4):
        row=rows[f'pt_organ_gun_{age}']
        assert grid_position(row)==(2,2) and row.find("instance_reference[@name='ui_menu']").get('value')==''
        check_key(row)
    assert sum(n.get('value')==ref('upgrade','pt_upgrade_organ_gun_4') for n in ext(shop,'upgrade_ext').iter('instance_reference'))==1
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
    assert slot.find("bool[@name='initialize_weapons_on_creation']").get('value')==donor.find("bool[@name='initialize_weapons_on_creation']").get('value')=='False',i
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
aveiro=ext(local[ref('ebps','pt_aveiro')],'spawner_ext').find("list[@name='spawn_items']")
guards=[row for row in aveiro if canonical(row.find("instance_reference[@name='squad']").get('value')).startswith('pt_reward_')]
assert len(guards)==4
assert {row.find("instance_reference[@name='squad']").get('value') for row in guards}=={
    ref('sbps',f'pt_reward_aveiro_ordenanca_{age}') for age in range(1,5)}
for row in guards:
    key=canonical(row.find("instance_reference[@name='squad']").get('value'))
    squad=local[ref('sbps',key)]
    assert ext(squad,'squad_loadout_ext').find(".//instance_reference[@name='type']").get('value')==ref('ebps',key)
    cost=ext(local[ref('ebps',key)],'cost_ext').find("group[@name='time_cost']")
    assert tuple(value(cost,k) for k in ('food','wood','gold','stone','time_seconds'))==(0,0,0,0,45),key
    assert value(ext(local[ref('ebps',key.replace('reward_aveiro_',''))],'cost_ext'),'time_seconds')==15
    assert grid_position(row)==(-1,-1)
    assert row.find("bool[@name='can_be_cancelled']").get('value')=='False'
    assert not row.find("instance_reference[@name='hotkey_binding']").get('value')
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
    assert (value(bag,'ui_position_row'),value(bag,'ui_position_column'))==((1,column) if active or name=='healing_strike' else (-1,-1))
    if active:
        check_key(bag)
        assert bag.find("enum[@name='ui_group_cast_type']").get('value')=='multi'
        assert all(n.get('value')=='union' for n in bag.findall(".//enum[@name='ui_combine_type']"))
    else:
        assert bag.find("enum[@name='activation']").get('value')=='always_on'
        assert value(bag,'range')==(8 if name=='healing_strike' else 24)
heal=local[ref('abilities','pt_healing_strike')].find('group')
for prop,expected in dict(ui_range='',ui_reticule=r'ui_reticule\aura_ring',
        ui_range_reticule_shows_while_active='False',ui_range_reticule_can_cast_only='False',
        ui_range_reticule_first_caster_only='True',use_simbox_to_simbox_range='False',
        ui_ability_can_display='True',hotkey_binding='',entity_tree='').items():
    field=heal.find(f".//*[@name='{prop}']")
    assert field is not None and field.get('value')==expected,prop
for prefix in ('pt_','pt_reward_'):
    for tier in (3,4):
        stem=prefix+'knight_of_christ_'+str(tier)
        ability=ref('abilities','pt_healing_strike')
        for kind,expected in [('ebps',1),('sbps',0)]:
            refs=[n.get('value') for n in local[ref(kind,stem)].iter('instance_reference')]
            assert refs.count(ability)==expected,(kind,stem)
print('Verified one hover-only Healing Strike reticule at 8 m on all four Knight variants.')
cards={canonical(k):v.find('group') for k,v in local.items() if canonical(k).startswith('pt_info_')}
assert len(cards)==23
dynamic={'pt_info_'+s for s in ('guard','marks','health','bell_of_the_feitoria','anchored_broadside','vow_of_the_order')}
dynamic.update('pt_info_guard_'+str(age) for age in (2,3,4))
assert dynamic <= set(cards)
assert all('pt_info_'+s not in cards for s in ('palmela','sintra','guimaraes','alcobaca','foundry','espingardeiro','organ_gun','frontier_rider','war_nau'))
for name,card in cards.items():
    assert grid_position(card)==(-1,-1) and card.find("enum[@name='activation']").get('value')=='always_on',name
    assert card.find("bool[@name='ui_ability_can_display']").get('value')=='True'
    assert not any(n.get('value') for n in card.iter() if n.get('name') in ('entity_tree','hotkey_binding','hotkey_name'))
    for tag in ('screen_name','help_text'):
        assert messages[card.find(f".//locstring[@name='{tag}']").get('value')]
    icon=card.find(".//file[@name='icon_name']").get('value')
    assert (icon=='influence_buff') == (name=='pt_info_health'),name
    if not icon.startswith('races\\') and icon!='influence_buff':assert (ASSETS/'ui/icons'/(icon+'.png')).is_file(),icon
    tech=name.removeprefix('pt_info_')
    gates=card.find("list[@name='requirements']")
    if name in dynamic:
        gate,=gates
        marker=ref('upgrade','pt_status_'+('guard' if tech.startswith('guard_') else tech))
        assert gate.get('value')==r'requirements\required_entity_upgrade'
        assert gate.find("instance_reference[@name='upgrade_name']").get('value')==marker
        assert gate.find("enum[@name='reason']").get('value')=='usage_and_display'
        for flag,expected in [('is_present','True'),('include_completed','True'),('include_queued','False')]:
            assert gate.find(f"bool[@name='{flag}']").get('value')==expected
        assert card.find("bool[@name='ui_visibility_ignore_prerequisite']").get('value')=='False'
        token=local[marker].find('group')
        assert not len(token.find("list[@name='upgrade_type']"))
        assert not any(n.get('value') for n in token.iter('state_tree_node'))
        assert value(token,'time_seconds')==0 and value(token,'local_max_limit')==1
        # Conditions can reference a marker. No producer offers it for research.
        assert not any(node.get('value')==marker for root in local.values()
                       for node in root.findall(".//instance_reference[@name='upgrade']"))
        assert token.find(".//bool[@name='ui_event_cue']").get('value')=='False'
    elif tech in T:
        gate,=gates
        assert gate.find("enum[@name='reason']").get('value')=='usage_and_display'
        assert gate.find("instance_reference[@name='upgrade_name']").get('value')==ref('upgrade','pt_'+tech)
        assert gate.find("bool[@name='include_queued']").get('value')=='False'
        assert gate.find("bool[@name='is_present']").get('value')=='True'
    else: assert not len(gates)
assert grid_position(local[ref('abilities','pt_montante_passive')].find('group'))==(-1,-1)
linked=set()
for k,unit in local.items():
    refs=[canonical(x.get('value')) for x in unit.iter('instance_reference') if x.get('name')=='ability' and canonical(x.get('value')) in cards]
    assert len(set(refs))==len(refs),k
    linked.update(refs)
    if k.startswith('sbps\\'):
        stem=canonical(k).replace('pt_reward_aveiro_','pt_').replace('pt_reward_','pt_')
        if stem.startswith('pt_ordenanca_'):
            age=stem[-1]
            suffix='' if age=='1' else '_'+age
            passive,active='pt_info_ordenanca'+suffix,'pt_info_guard'+suffix
            assert set(refs)=={passive,'pt_info_ordenanca_drill',active},k
            for part in (cards[passive],cards[active],ext(unit,'squad_ui_ext')):
                label=part.find(".//locstring[@name='help_text']").get('value')
                assert '+'+age+' damage' in messages[label],(k,label)
        if stem.startswith('pt_monteiro_'): assert refs==['pt_info_monteiro'],k
        if stem.startswith(('pt_espingardeiro_', 'pt_frontier_rider_', 'pt_organ_gun_')): assert not refs,k
assert linked==set(cards)
print('Verified 23 info cards, including 4 tiers of passive and active Feitoria Guard.')
sources=expected_blockers-{'pt_capital'}
receivers={'pt_capital','pt_town_center','pt_dock','pt_house','pt_mill','pt_farm',
           'pt_lumber_camp','pt_mining_camp','pt_market','pt_monastery','pt_university',
           'pt_alcobaca','pt_sintra','pt_batalha'}
expected_cards={
    **{('guard' if t==1 else f'guard_{t}'):{'pt_'+prefix+'ordenanca_'+str(t)
       for prefix in ('','reward_','reward_aveiro_')} for t in range(1,5)},
    'marks':{'pt_archer_2','pt_archer_3','pt_archer_4','pt_crossbowman_3','pt_crossbowman_4'},
    'health':receivers, 'bell_of_the_feitoria':{'pt_feitoria','pt_aveiro'},
    'vow_of_the_order':{'pt_'+prefix+'knight_of_christ_'+str(t) for prefix in ('','reward_') for t in (3,4)},
    'anchored_broadside':{'pt_war_nau_3'},
}
for key,targets in expected_cards.items():
    kind='ebps' if key in ('health','bell_of_the_feitoria') else 'sbps'
    found={path for path,b in local.items() if any(n.get('value')==ref('abilities','pt_info_'+key)
           for n in b.iter('instance_reference'))}
    assert found=={ref(kind,stem) for stem in targets}, (key,found)
    for stem in targets:
        actor=local[ref('ebps',stem)]
        while ext(actor,'upgrade_ext') is None:
            parent=actor.find("instance_reference[@name='parent_pbg']").get('value')
            actor=local[parent] if parent in local else load('ebps',parent)
print('Verified per-entity upgrade support for all 38 active card recipients.')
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
print('Verified grid hotkeys, ability positions, group cast flags, 2 influence sources and 14 receivers.')
from roster import BUILDINGS
from texts import B
from landmark_labels import LANDMARK_LABELS
economy=(ASSETS/'scar/pt/economy.scar').read_text(encoding='utf-8')
civilians=economy.split('local civilian = {',1)[1].split('}',1)[0]
assert set(re.findall(r'(pt_\w+)\s*=\s*true',civilians))==receivers
for key in [*BUILDINGS,'feitoria']:
    stem='pt_'+key
    root=local[ref('ebps',stem)]
    parent=root.find("instance_reference[@name='parent_pbg']").get('value')
    panels=[u for b in (root,*lineage('ebps',parent)) if (u:=ext(b,'ui_ext')) is not None]
    assert panels and not root.findall('variant'),stem
    for panel in panels:
        assert not any(n.get('value') in {'11197023','11227030','11215384','11274094'}
                       for n in panel.iter('locstring')),stem
        assert not any(n.get('value') for n in panel.findall("instance_reference[@name='district_info']")),stem
    if key in B:
        assert not any(n.get('value') for panel in panels for n in
                       panel.findall("template_reference[@name='help_text_formatter']")),stem
        for field,expected in zip(('screen_name','extra_text','help_text'),B[key]):
            label=panels[0].find(f"locstring[@name='{field}']")
            if field=='extra_text' and key in LANDMARK_LABELS:
                ident,donor=LANDMARK_LABELS[key]
                official=ext(load('ebps',donor),'ui_ext').find("locstring[@name='extra_text']")
                assert label.get('value')==official.get('value')==str(ident),stem
                assert label.get('overrideParent')=='True' and not label.get('mod'),stem
            else:
                assert label.get('mod')==GUID and messages[label.get('value')]==expected,(stem,field)
    if key in ('wall','wall_bastion','palisade','palisade_bastion'):
        assert any(p.find("template_reference[@name='help_text_formatter']/locstring[@name='formatter']") is not None for p in panels),stem
    rows=[r for panel in panels for r in panel.findall("list[@name='ui_extra_infos']/template_reference")]
    if stem not in receivers:
        assert not rows,stem
        continue
    assert ext(root,'ui_ext') is panels[0] and panels[0].get('List.ParentItemID')==panels[1].get('List.ItemID'),stem
    assert panels[0].find("list[@name='ui_extra_infos']").get('overrideParent')=='True',stem
    row,=rows
    assert row.find("file[@name='icon']").get('value')=='influence_decorator',stem
    assert row.find("template_reference[@name='description_formatter']").get('value')=='',stem
    label=row.find("locstring[@name='description']")
    assert label.get('mod')==GUID and messages[label.get('value')]=='Gains +40% maximum Health within 2 tiles of a Feitoria or Aveiro Saltworks.',stem
print('Checked all 33 building tooltips, native wall text and the 14 SCAR influence recipients.')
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
def prop(node,key):
    return node.find(f"*[@name='{key}']").get("value")

unlock=ref('upgrade','pt_montante')
elite=resolve('upgrade','upgrade_unit_manatarms_4')
passive=local[ref('abilities','pt_montante_passive')].find('group')
assert passive.find(".//file[@name='icon_name']").get('value')==r'technology\pt_montante'
assert prop(passive,'entity_tree')==''
for age in (3,4):
    base=f'pt_manatarms_{age}'
    upgraded=f'pt_montante_{age}'
    normal,converted=[local[ref('ebps',u)] for u in (base,upgraded)]
    assert prop(normal,'parent_pbg')==prop(converted,'parent_pbg')
    assert ext(converted,'health_ext') is None
    ordinary,alternate=ext(normal,'tier_ext').find('list')
    special,=ext(converted,'tier_ext').find('list')
    assert len(ordinary)==len(alternate)==len(special)==5-age
    for row in [*alternate,*special[1:]]:
        same=row is alternate[0]
        assert prop(row,'statetree_tier_requirements_pbg')==(unlock if same else elite)
        for field,cat in [('entity','ebps'),('squad','sbps')]:
            assert prop(row,'statetree_tier_pgb_upgrade_target_'+field)==ref(cat,upgraded if same else 'pt_montante_4')
    for stem in (base,upgraded):
        squad=local[ref('sbps',stem)]
        assert ext(squad,'squad_loadout_ext').find(".//instance_reference[@name='type']").get('value')==ref('ebps',stem)
        refs={item.get('value') for item in squad.iter('instance_reference')}
        assert (ref('abilities','pt_montante_passive') in refs)==(stem==upgraded)
        gates={prop(r,'upgrade_name'):prop(r,'is_present') for r in ext(squad,'squad_requirement_ext').find('list')}
        assert gates[unlock]==str(stem==upgraded) and gates[elite]==str(age==4)
        for producer in ('barracks','guimaraes'):
            rows=ext(local[ref('ebps','pt_'+producer)],'spawner_ext').find("list[@name='spawn_items']")
            item,=[r for r in rows if prop(r,'squad')==ref('sbps',stem)]
            assert value(item.find("group[@name='ui_position']"),'ui_position_column')==2
    for suffix in ('','_charge'):
        bag=local[ref('weapon',upgraded+suffix)].find('group')
        source=load('weapon',f'weapon_manatarms_{age}'+suffix).find('group')
        for k in ('min','max'):
            path=f"group[@name='damage']/float[@name='{k}']"
            assert [v.get('value') for v in bag.findall(path)]==[v.get('value') for v in source.findall(path)]
        area=bag.find("group[@name='area_effect']")
        assert value(area,'outer_radius')==1.5
        assert [value(area,k) for k in ('angle_left','angle_right')]==[-145,145]
        for group,expected in [('damage',[.3,.2,.1]),('distance',[.5,.75,1])]:
            assert [value(area.find(f"group[@name='{group}']"),k) for k in ('near','mid','far')]==expected
print('Montante native paired tiers, shared training slots, passive and cleave profiles verified')
looks=['tier1_spearman_sco','tier2_spearman_sco','earlsguard_3_lan','earlsguard_4_lan']
for age in range(1,5):
    for suffix in ('','_charge','_brace'):
        label=local[ref('weapon',f'pt_ordenanca_{age}'+suffix)].find("group/locstring[@name='ui_name']")
        assert label.get('value')=='11273607' and not label.get('mod') and label.get('overrideParent')=='True'
    for prefix in ('pt_', 'pt_reward_'):
        body=local[ref('ebps',f'{prefix}ordenanca_{age}')]
        tiers=ext(body,'tier_ext').findall(".//instance_reference[@name='attachments']")
        wrappers=ext(body,'combat_ext').findall(".//template_reference[@name='non_entity_weapon_wrapper']")
        axe=resolve('attachments','wpn_melee_manatarms_lochaber_axe_sco')
        assert sum(w.find("instance_reference[@name='animator_attachments']").get('value')==axe for w in wrappers)==3
        assert [canonical(t.get('value')) for t in tiers]==looks[age-1:],(age,prefix)
charter=local[ref('upgrade','pt_light_cavalry_charter')]
slots=charter.findall(".//group[@name='ui_position']")
assert slots and all((value(s,'ui_position_row'),value(s,'ui_position_column'))==(3,1) for s in slots)
assert charter.find(".//string[@name='hotkey_name']").get('value')=='Z'
assert canonical(charter.find(".//instance_reference[@name='hotkey_binding']").get('value'))=='tech_upgrade_cavalry_chivalry_fre'
print('Checked Feitoria art, Ordenanca age appearances, Palmela rewards and Stable Charter slot.')
print('Checked',len(local),'local instances and',len(parents),'official ancestors, prices, ages, gates and landmark state.')


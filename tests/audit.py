"""Audit authored references and official parent chains against the installed game."""
from pathlib import Path
import sys, json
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
for name in ('feitoria','aveiro'):
    b=local[ref('ebps','pt_'+name)]
    assert value(ext(b,'hold_ext'),'num_slots')==8
    assert len(ext(b,'combat_ext').find("list[@name='hardpoints']"))==11
    blockers={canonical(v.get('value')) for v in ext(b,'construction_ext').iter('instance_reference') if v.get('name')=='is_entity_pbg'}
    assert {'pt_capital','pt_feitoria','pt_aveiro'}<=blockers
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


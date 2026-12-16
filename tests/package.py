"""Read a local, unencrypted SGA 11. Verify runtime files against the build inputs."""
from pathlib import Path
from landmark_labels import LANDMARK_LABELS
import hashlib,struct,zlib,sys
from xml.etree import ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
A=ROOT/'mod/Portuguese/assets'
p=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'output/editor-build/extension/Portuguese/Portuguese.sga'
data=p.read_bytes()
assert data[:12]==b'_ARCHIVE\x0b\0\0\0'
assert data[12:140].decode('utf-16le').rstrip('\0')==ET.parse(A/'attrib/Portuguese.xml').getroot().get('guid')
header,hs,start,size=struct.unpack_from('<QIQI',data,140)
assert header+hs<=len(data) and start+size<=len(data)
_,_,dirs,n,files,m,names,ns=struct.unpack_from('<8I',data,header)
def string(at):
    s=header+names+at
    return data[s:data.index(b'\0',s,header+hs)].decode().replace('\\','/').lower()
members={}
for i in range(n):
    di,_,_,a,b=struct.unpack_from('<5I',data,header+dirs+20*i)
    assert a<=b<=m
    for j in range(a,b):
        name,_,pos,packed,raw,_,codec,_=struct.unpack_from('<2IQ2I2BI',data,header+files+30*j)
        path=(string(di)+'/'+string(name)).lstrip('/')
        assert path not in members and pos+packed<=size and packed>0,path
        block=data[start+pos:start+pos+packed]
        if codec in (1,2):block=zlib.decompress(block)
        elif codec==3:
            import brotli
            block=brotli.decompress(block)
        else:assert codec==0,codec
        assert len(block)==raw,path
        members[path]=block
def normalize(x):return x.decode('utf-8-sig').replace('\r\n','\n').strip()
for path in (A/'scar').rglob('*.scar'):
    key=path.relative_to(A).as_posix().lower()
    assert normalize(members[key])==normalize(path.read_bytes()),key
for path in (A/'attrib/instances').rglob('*.xml'):
    key='attrib/'+path.relative_to(A/'attrib/instances').with_suffix('.rgd').as_posix().lower()
    assert key in members,key
for path in (A/'ui/icons').rglob('*.png'):
    key=path.relative_to(A).with_suffix('.rrtex').as_posix().lower()
    assert key in members,key
for key in ('mod.bin','scar/winconditions/portuguese.bin','en/en.ucs','es/es.ucs'):assert key in members,key
assert 'ui/icons/pt_five_shields.rrtex' in members
assert 'scar/pt/flags.scar' not in members and 'ui/images/portuguese/five_shields.rrtex' not in members
def contains(block,text):
    return any(text.encode(enc) in block for enc in ('utf-8','utf-16le'))
squads = [v for k,v in members.items() if k.startswith('attrib/sbps/portuguese/')]
assert len(squads)==69 and all(contains(v,'pt_five_shields') for v in squads)
mode=members['scar/winconditions/portuguese.bin']
option_keys=ET.parse(A/'scar/winconditions/portuguese.rdo').findall(".//DataProperty[@Name='m_key']")
assert len(option_keys)==22
for prop in option_keys:
    assert contains(mode,prop.get('Value')),prop.get('Value')
assert not any('pt_monteiro_' in k and '_brace.rgd' in k for k in members)
flight='pt_monteiro_javelin_projectile'
assert contains(members[f'attrib/ebps/portuguese/{flight}.rgd'],'projectile_javelin_poison')
for age in (2,3,4):
    assert contains(members[f'attrib/weapon/portuguese/pt_monteiro_{age}_throw.rgd'],flight)
    for prefix in ('pt_', 'pt_reward_'):
        actor=members[f'attrib/ebps/portuguese/{prefix}monteiro_{age}.rgd']
        assert contains(actor, f'wpn_range_javelin_{age}')
        assert contains(actor, f'wpn_melee_kanabo_{age}_2handmace_jpn_ha_sen')
        assert not contains(actor, f'wpn_melee_spearman_{age}')
for name,(ident,_) in LANDMARK_LABELS.items():
    block=members[f'attrib/ebps/portuguese/pt_{name}.rgd']
    assert struct.pack('<I',ident) in block,(name,ident)
print('Verified all six native landmark class strings in the compiled blueprints.')
for lang in ('en','es'):
    strings=members[f'{lang}/{lang}.ucs']
    assert contains(strings,'Feitoria limit reached (+1 per Age, +2 with Royal Charters)')
    assert contains(strings,'For every 10 resources dropped off here')
    assert contains(strings,'in 45 seconds when queue space and Population allow.')
    assert contains(strings,'Gains +40% maximum Health within 2 tiles of a Feitoria or Aveiro Saltworks.')
    for seconds in range(1,11):
        assert contains(strings, f'Bell  ·  {seconds}s')
assert not contains(members['attrib/ebps/portuguese/pt_blacksmith.rgd'],'blacksmith_construction_complete_fre')
abbey=members['attrib/ebps/portuguese/pt_alcobaca.rgd']
for field in ('pt_monk_3','produce_monk','MonasterySelectionDataTemplate','common_landmark_with_relic_shared_death','wonder_age2_bamberg_cathedral_hre'):
    assert contains(abbey,field),field
assert not contains(abbey,'guild_hall_construction_complete_fre')
assert contains(abbey,'landmark_age2_religious') and not contains(abbey,'pt_alcobaca_schema')
assert 'attrib/statemodel_schema/portuguese/pt_alcobaca_schema.rgd' not in members
assert contains(members['attrib/upgrade/portuguese/pt_upgrade_organ_gun_4.rgd'],'building_siege_upgrade')
for age in (3,4):
    key=f'pt_montante_{age}'
    assert contains(members[f'attrib/ebps/portuguese/pt_manatarms_{age}.rgd'],key)
    assert contains(members[f'attrib/sbps/portuguese/{key}.rgd'],'pt_montante_passive')
    assert contains(members[f'attrib/ebps/portuguese/{key}.rgd'],'wpn_melee_landsknecht_hre')
    for site in ('barracks','guimaraes'):
        assert contains(members[f'attrib/ebps/portuguese/pt_{site}.rgd'],key)
castle=members['attrib/ebps/portuguese/pt_palmela.rgd']
recipients={'capital','town_center','house','mill','farm','lumber_camp','mining_camp','market',
            'dock','monastery','university','alcobaca','sintra','batalha'}
for stem in recipients|{'keep','range','stable','guimaraes','foundry','feitoria','aveiro'}:
    block=members[f'attrib/ebps/portuguese/pt_{stem}.rgd']
    assert block.count(b'influence_decorator')==int(stem in recipients),stem
    assert not contains(block,'influence_buff'),stem
    # Compiled locstrings use little-endian IDs, including formatter text.
    for french in (11197023,11227030,11215384,11274094):
        assert struct.pack('<I',french) not in block,(stem,french)
for field in ('pt_reward_ordenanca_3','upgrade_keep_springald','upgrade_keep_cannon','pt_reconquista_monteiro','garrison_keep','landmark_keep_construction_complete'):
    assert contains(castle,field),field
for stem,model in [('frontier_rider_2','tier2_cavalry_horseman_nrm'),('knight_of_christ_3','knight_templar_3_tem'),
                   ('ordenanca_3','earlsguard_3_lan'),('ordenanca_4','earlsguard_4_lan'),
                   ('knight_of_christ_4','tier1_templar_master_cru'),('espingardeiro_4','tier4_handcannon_hre'),
                   *[(f'monteiro_{age}',f'spearman_{age}_tem') for age in (2,3,4)]]:
    for prefix in ('pt_', 'pt_reward_'):
        key='attrib/ebps/portuguese/'+prefix+stem+'.rgd'
        assert contains(members[key],model),key
for age in (1,2):
    assert contains(members[f'attrib/ebps/portuguese/pt_ordenanca_{age}.rgd'],f'tier{age}_spearman_sco')
assert not any('/pt_feitoria_tier_' in k or '/pt_aveiro_tier_' in k or '/pt_allow_base_' in k for k in members)
for stem in ('feitoria','aveiro'):
    fort=members[f'attrib/ebps/portuguese/pt_{stem}.rgd']
    for tag in ('garrison_keep','pt_wpn_range_town_center_arrows_garrison_non_capital_additional_tc',
                'pt_feitoria_influence','pt_capital','pt_feitoria','pt_aveiro'):
        assert contains(fort,tag),(stem,tag)
    assert contains(fort,'core_building_scuttle')==(stem=='feitoria'),stem
    assert all(contains(fort,t) for t in ('hold_return_to_work','town_center_town_bell','pt_bell_of_the_feitoria')),stem
    assert fort.count(struct.pack('<f',40))>=3,stem
fort=members['attrib/ebps/portuguese/pt_feitoria.rgd']
for tag in ('building_wonder_age1','ott_landmark_a_01','ott_lan_a_01','ott_const_land_a_01',
            'pt_cap_reached','pt_royal_charters','feudal_age','castle_age','imperial_age'):
    assert contains(fort,tag),tag
assert not contains(fort,'tier1_town_center_control_fre')
assert not contains(fort,'building_rogue_vassal_settlement_west')
assert contains(members['attrib/ebps/portuguese/pt_wpn_range_town_center_arrows.rgd'],'pt_fort_arrow')
assert struct.pack('<f',28) in members['attrib/weapon/portuguese/pt_fort_arrow.rgd']
for i,kind in enumerate(('naval_arrowslits','outpost_springald','outpost_cannon'),1):
    assert contains(members[f'attrib/upgrade/portuguese/pt_fort_arrow_{i}.rgd'],'upgrade_'+kind)
for age in range(1,5):
    aveiro=members['attrib/ebps/portuguese/pt_aveiro.rgd']
    guard=f'pt_reward_aveiro_ordenanca_{age}'
    assert contains(aveiro,guard) and not contains(aveiro,f'pt_reward_ordenanca_{age}')
    assert not contains(members['attrib/ebps/portuguese/pt_palmela.rgd'],guard)
    assert struct.pack('<f',45) in members[f'attrib/ebps/portuguese/{guard}.rgd']
    for prefix in ('pt_', 'pt_reward_', 'pt_reward_aveiro_'):
        assert contains(members[f'attrib/ebps/portuguese/{prefix}ordenanca_{age}.rgd'],'wpn_melee_manatarms_lochaber_axe_sco')
assert contains(members['attrib/ebps/portuguese/pt_dock.rgd'],'pt_fishing_boats')
assert contains(members['en/en.ucs'],'Atlantic Mariners')
assert contains(members['attrib/ebps/portuguese/pt_sintra.rgd'],'hohenzollern')
assert contains(members['attrib/ebps/portuguese/pt_organ_gun_3.rgd'],'pt_upgrade_organ_gun_4')
assert contains(members['attrib/abilities/portuguese/pt_healing_strike.rgd'],'aura_ring')
for prefix in ('pt_','pt_reward_'):
    for tier in (3,4):
        assert contains(members[f'attrib/ebps/portuguese/{prefix}knight_of_christ_{tier}.rgd'],'pt_healing_strike')
        assert not contains(members[f'attrib/sbps/portuguese/{prefix}knight_of_christ_{tier}.rgd'],'pt_healing_strike')
cards={k for k in members if k.startswith('attrib/abilities/portuguese/pt_info_')}
assert len(cards)==23
for age in range(1,5):
    suffix='' if age==1 else f'_{age}'
    status=members[f'attrib/abilities/portuguese/pt_info_guard{suffix}.rgd']
    assert contains(status,'pt_status_guard') and contains(status,'pt_aura_guard')
    for prefix in ('','reward_','reward_aveiro_'):
        guard=members[f'attrib/sbps/portuguese/pt_{prefix}ordenanca_{age}.rgd']
        assert all(contains(guard,'pt_info_'+key+suffix) for key in ('guard','ordenanca'))
for effect in ('guard','marks'):
    icon='pt_aura_'+effect
    block=members['attrib/abilities/portuguese/pt_info_'+effect+'.rgd']
    assert contains(block,icon) and not contains(block,'influence_buff'),effect
    assert 'ui/icons/ability/'+icon+'.rrtex' in members
for card in ('pt_info_health','pt_feitoria_influence'):
    assert contains(members['attrib/abilities/portuguese/'+card+'.rgd'],'influence_buff'),card
notices=normalize(members['scar/pt/effects.scar'])
assert struct.pack('<f',53) in members['attrib/ebps/portuguese/pt_scout.rgd']
boat=members['attrib/ebps/portuguese/pt_fishing_boat.rgd']
assert all(struct.pack('<f',v) in boat for v in (45,7.5))
assert 'sight_radius_modifier' not in notices and 'speed_maximum_modifier' not in notices
assert not contains(members['attrib/ebps/portuguese/pt_aveiro.rgd'],'landmark_kings_palace_construction_complete')
economy=normalize(members['scar/pt/economy.scar'])
assert 'Modify_PlayerPopCap(p.player, 10, MUT_Addition)' in economy
assert 'max_personnel_cap_player_modifier' not in economy+notices
assert 'personnel_cap_player_modifier' not in notices
assert 'icons/influence_buff' not in notices and 'icons/ability/pt_' not in notices
for skill in ('bell_of_the_feitoria','vow_of_the_order','anchored_broadside'):
    assert 'ui/icons/ability/pt_'+skill+'.rrtex' in members
    assert contains(members['attrib/abilities/portuguese/pt_'+skill+'.rgd'],'pt_'+skill)
for effect in ('guard','marks','health','bell_of_the_feitoria','anchored_broadside','vow_of_the_order'):
    assert 'attrib/upgrade/portuguese/pt_status_'+effect+'.rgd' in members
    assert contains(members['attrib/abilities/portuguese/pt_info_'+effect+'.rgd'],'pt_status_'+effect)
for tech in ('royal_charters','light_cavalry_charter','nau_broadsides','aljubarrota_marksmen','feitoria_trade_routes','ordenanca_drill'):
    assert contains(members['attrib/abilities/portuguese/pt_info_'+tech+'.rgd'],'pt_'+tech)
for locale in ('en','es'):
    strings=members[f'{locale}/{locale}.ucs']
    assert contains(strings,'Two-Handed Club') and not contains(strings,'Hunting Javelin')
    assert not contains(strings,'Early Gunpowder')
    assert contains(strings,'30%, 20% or 10% damage')
    for age in range(1,5):
        assert contains(strings,f'+{age} damage, +1 melee armor and +1 ranged armor.')
for age in range(1,5):
    for suffix in ('','_charge','_brace'):
        attack=members[f'attrib/weapon/portuguese/pt_ordenanca_{age}{suffix}.rgd']
        assert struct.pack('<I',11273607) in attack,(age,suffix)
assert contains(members['attrib/sbps/portuguese/pt_reward_monteiro_3.rgd'],'pt_info_monteiro')
assert contains(members['attrib/ebps/portuguese/pt_naval_combat_ship_3.rgd'],'tier3_naval_combat_ship_hre')
assert not any('pt_monteiro_dagger' in k or 'pt_wpn_range_naval_springald_' in k for k in members)
naval=members['attrib/upgrade/portuguese/pt_nau_broadsides.rgd']
assert contains(naval,'building_naval_upgrade') and contains(naval,'tech_upgrade_long_guns_fre')
assert contains(members['attrib/upgrade/portuguese/pt_light_cavalry_charter.rgd'],'tech_upgrade_cavalry_chivalry_fre')
print('Verified',len(members),'archive files including all scripts, compiled instance paths, icons, mode and locales')
print('SHA256',hashlib.sha256(data).hexdigest())


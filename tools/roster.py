"""Map every Portuguese roster entry to a local identity before resolving producers."""
from native import *
import native
import units

BUILDINGS = dict(
    capital='town_center_capital', town_center='town_center', house='house_control',
    mill='econ_food_control', lumber_camp='econ_wood_control', mining_camp='econ_mining_camp_control',
    market='econ_market_control', farm='resource_farm', barracks='unit_infantry_control',
    range='unit_ranged_control', stable='unit_cavalry_control', dock='unit_naval',
    monastery='unit_religious_control', workshop='unit_siege_control',
    university='tech_university_control', blacksmith='tech_unit_infantry_control',
    outpost='defense_outpost', keep='defense_keep', wall='defense_wall',
    wall_gate='defense_wall_gate', wall_bastion='defense_wall_bastion',
    tower='defense_tower', palisade='defense_palisade', palisade_gate='defense_palisade_gate',
    palisade_bastion='defense_palisade_bastion',
    aveiro='landmark_age1_chamber_of_commerce', guimaraes='landmark_age1_casernes_centrales',
    alcobaca='landmark_age2_guild_hall', palmela='landmark_age3_le_grande_university',
    foundry='landmark_age3_ecole_de_poudre_a_canon', sintra='landmark_age2_la_chateau_rouge',
    batalha='wonder_age4_la_grande_cathedral')
ROLES = dict(aveiro='feitoria',guimaraes='barracks',alcobaca='monastery',palmela='keep',
             foundry='workshop',sintra='university')
MAP={}
def link(cat,src,name):
    MAP[resolve(cat,src)]=ref(cat,'pt_'+name)

def roster():
    for name,base in BUILDINGS.items():
        donor='building_'+base+'_fre'
        clone('ebps',donor,'pt_'+name)
        link('ebps',donor,name)
    clone('ebps','building_town_center_fre','pt_feitoria')
    for base in ('villager_1 scout_1 archer_2 archer_3 archer_4 horseman_2 horseman_3 horseman_4 '
                 'manatarms_3 manatarms_4 spearman_1 spearman_2 spearman_3 spearman_4 '
                 'crossbowman_3 crossbowman_4 monk_3 trade_cart ram_3 workshop_ram_3 siege_tower_3 '
                 'bombard_4 mangonel_3 springald_3 trebuchet_4_cw naval_combat_ship_3 '
                 'naval_combat_warship_4 naval_fireship_3 naval_fishing_boat_2 naval_trade_ship_3 '
                 'naval_transport_ship_2 naval_war_galley_3').split():
        name=dict(villager_1='villager',scout_1='scout',naval_fishing_boat_2='fishing_boat',
                  trade_cart='trader',naval_trade_ship_3='trade_ship').get(base,base)
        for cat in ('ebps','sbps'):
            donor='unit_'+('naval_combat_ship_2' if cat=='sbps' and base=='naval_combat_ship_3' else base)+'_fre'
            # The French profiles are the Arbalétrier and discounted War Cog.
            standard=base.startswith('crossbowman') or base=='naval_combat_ship_3'
            actual=donor.replace('_fre','_hre') if standard else donor
            root=clone(cat,actual,'pt_'+name)
            if base=='naval_combat_ship_3' and cat=='ebps':
                # Inherit normal repair interactions without HRE inspiration.
                root.find("list[@name='extensions']").remove(ext(root,'interactive_object_ext'))
            link(cat,donor,name)
            link(cat,actual,name)
    # Age of Discovery only extends normal sight. Keep native detection.
    for name in ('pt_scout','pt_fishing_boat'):
        unit=created['ebps',name]
        parent=unit.find("instance_reference[@name='parent_pbg']").get('value')
        sight=ext(load('ebps',parent),'sight_ext')
        radius=sight.find("group[@name='sight_package']/float[@name='outer_radius']")
        units._set(units._ext(native,unit,'sight'),'sight_package/outer_radius',float(radius.get('value'))+3*4)
    moving=units._ext(native,created['ebps','pt_fishing_boat'],'moving')
    scaling=units._path(moving,'speed_scaling_table','enum_table')
    units._set(scaling,'default_speed',1.875*4)
    units.generate(native)
    for cat in ('ebps','sbps'):
        for donor,target in {'knight_2':'knight_of_christ_3','knight_3':'knight_of_christ_3',
                             'knight_4':'knight_of_christ_4','handcannon_4':'espingardeiro_4',
                             'ribauldequin_4':'organ_gun_4','cannon_4':'bombard_4',
                             'naval_galleass_4':'war_nau_3','trade_cart_chamber_of_commerce':'trader'}.items():
            link(cat,'unit_'+donor+'_fre',target)
    for i in [2,3,4]:
        for cat in ['ebps','sbps']:
            for donor,new in [('knight','knight_of_christ'),('spearman','monteiro')]:
                if (cat,'pt_'+new+'_'+str(i)) in sources:
                    MAP[sources[cat,'pt_'+new+'_'+str(i)]]=ref(cat,'pt_'+new+'_'+str(i))
    MAP[resolve('upgrade','upgrade_unit_crossbowman_4_fre')]=resolve('upgrade','upgrade_unit_crossbowman_4')

def remap():
    for (cat,stem),root in created.items():
        for node in root.iter('instance_reference'):
            if node.get('name')=='parent_pbg': continue
            old=node.get('value','')
            target=MAP.get(old,old)
            if target!=old:
                node.set('value',target)
                node.set('overrideParent','True')
            if '\\portuguese\\' in target:
                node.set('mod',GUID)
            if target.startswith('racebps\\') and node.get('name') in ('race_type','squad_race_type','race'):
                node.set('value','racebps\\english')

def catalog():
    path=ASSETS/'scar/pt/catalog.scar'
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',encoding='utf8') as stream:
        stream.write('-- Generated by tools/generate.py\nPT_GUID = "'+GUID+':"\nPT_Catalog = {\n')
        half=ext(created['ebps','pt_feitoria'],'site_ext').find("group[@name='footprint_scale']/float[@name='x']")
        stream.write('    fortHalfWidth = {pt_feitoria = '+half.get('value')+', pt_aveiro = 8},\n')
        stream.write('    buildings = {\n')
        for key in sorted([*BUILDINGS,'feitoria']):
            stream.write('        "pt_'+key+'",\n')
        stream.write('    },\n')
        for cat,field in [('ebps','entities'),('sbps','squads')]:
            stream.write('    '+field+' = {\n')
            for c,stem in sorted(created):
                if c==cat: stream.write('        "'+stem+'",\n')
            stream.write('    },\n')
        stream.write('}\n')


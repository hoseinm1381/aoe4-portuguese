"""Age requirements, per-unit tiers, technologies and command cards."""
from roster import *
from texts import *

AGES={2:r'upgrade\dev\ages\feudal_age',3:r'upgrade\dev\ages\castle_age',4:r'upgrade\dev\ages\imperial_age'}
PRODUCERS=dict(ordenanca='feitoria',monteiro='barracks',frontier_rider='range',
               knight_of_christ='stable',espingardeiro='range',organ_gun='workshop',war_nau='dock')
SLOTS=dict(ordenanca=1,monteiro=3,frontier_rider=4,knight_of_christ=2,espingardeiro=3,organ_gun=2,war_nau=4)
def training_slot(slug):
    if slug=='war_nau':return 3,2
    return (2 if slug=='organ_gun' else 1),SLOTS[slug]
EXTRA={x:[] for x in BUILDINGS|{'feitoria':None}}
def field(element,key,value):
    for node in element.iter():
        if node.get('name')==key and 'value' in node.attrib:
            node.attrib.update(value=str(value),overrideParent='True')
# Use registered vanilla bindings whose default combos match the PC grid.
GRID=('QWERT','ASDFG','ZXCVB')
TRAIN=dict(ordenanca='train_spearman',monteiro='train_landsknecht',
    frontier_rider='produce_horsearcher',knight_of_christ='produce_knight',
    espingardeiro='produce_handcannoneer',organ_gun='produce_ribauldequin',war_nau='produce_galleass')
TECH=dict(monteiro='tech_upgrade_landsknecht',frontier_rider='tech_upgrade_horsearcher',
    knight_of_christ='tech_upgrade_knight',espingardeiro='tech_upgrade_genitour_tem',
    organ_gun='tech_upgrade_reload_drills_chi',war_nau='tech_upgrade_extra_hammocks_chi',
    aljubarrota_marksmen='tech_phalanx',ordenanca_drill='tech_armor_clad',
    feitoria_trade_routes='tech_steel_barding',royal_charters='tech_repeater_damage',
    montante='tech_heavy_maces',light_cavalry_charter='tech_upgrade_cavalry_chivalry_fre',
    nau_broadsides='tech_upgrade_greased_axles_improved_mon')
def bind_grid(element,row,col,binding):
    path=resolve('hotkeys',binding)
    key=GRID[row-1][col-1]
    assert load('hotkeys',path).find(".//*[@name='combo_primary']").get('value')==key,binding
    field(element,'hotkey_binding',path)
    field(element,'hotkey_name',key)
def position(element,row,col):
    field(element,'ui_position_row',row)
    field(element,'ui_position_column',col)
    squad=element.find("*[@name='squad']")
    if squad is not None:
        slug=squad.get('value').split('\\')[-1].removeprefix('pt_').rsplit('_',1)[0]
        bind_grid(element,row,col,TRAIN[slug])
    elif element.find("*[@name='ebp']") is not None:
        bind_grid(element,row,col,'build_barbican_of_the_sun_chi')
def single(root):
    for variant in root.findall('variant'):root.remove(variant)
    return root
def requirement(upgrade,present=True,display=True,index=0,entity=False):
    if entity:
        r=load('abilities','flame_douse_hre').find(".//template_reference[@value='requirements\\required_entity_upgrade']")
    else:
        r=ext(load('sbps','unit_spearman_1'),'squad_requirement_ext').find('list')[index]
    field(r,'upgrade_name',upgrade)
    field(r,'is_present',str(present))
    field(r,'reason','usage_and_display' if display else 'usage')
    return r
def building_identity():
    # Apply after the landmark and Town Center UI transplants, before tier copies.
    for key in ('guimaraes','capital'):
        field(ext(created['ebps','pt_'+key],'ui_ext'),'district_info','')
    for key,group in [('guimaraes','barracks'),('sintra','university'),('feitoria','pt_feitoria')]:
        field(ext(created['ebps','pt_'+key],'ui_ext'),'selection_group',group)
    fort=created['ebps','pt_feitoria']
    # The Malian pit mine uses a visible economic structure marker.
    field(ext(fort,'ui_ext'),'minimap_icon',r'minimap\structure')
    labels=ext(fort,'type_ext').find("list[@name='unit_type_list']")
    # Keep resource_drop_off, land_food_deposit, town_bell_target and defensive labels.
    tc={'hq','town_center','town_center_non_capital','town_center_or_landmark','scar_town_center'}
    labels[:]=[node for node in labels if node.get('value') not in tc]
    labels.set('overrideParent','True')

def upgrade_identity(root,name,age=None):
    # Use native classification (Chivalry, Wheelbarrow, Archer) independently
    # of the requirements that enforce age and previous-tier availability.
    types=root.find("group/list[@name='upgrade_type']")
    types.set('overrideParent','True')
    if age is None:
        types[:]=[]
        return
    if name in T:
        kind='economic' if name in ('feitoria_trade_routes','royal_charters') else 'military'
        tags=[kind+'_upgrade','scar_'+kind+'_upgrade','scar_nontiered_upgrade']
    else:
        tags=['military_upgrade','scar_unit_upgrade','scar_tiered_upgrade']
    tags.append('scar_'+AGES[age].split('\\')[-1]+'_upgrade')
    # Preserve the donor's item IDs within the replaced enum list.
    types[:]=types[:len(tags)]
    for node,value in zip(types,tags,strict=True):node.set('value',value)

def research(name,age,cost,seconds,title,kind,description,icon,producer,row,col,previous=None):
    root=single(clone('upgrade','upgrade_unit_archer_3','pt_'+name))
    upgrade_identity(root,name,age)
    bag=root.find('group')
    for resource,amount in zip(('food','wood','gold'),cost):field(bag.find("group[@name='time_cost']"),resource,amount)
    field(bag,'time_seconds',seconds)
    slug=name if name in T else name.removeprefix('upgrade_').rsplit('_',1)[0]
    if slug=='organ_gun':
        # Match the Ballista Elephant's two separate siege grids, including
        # the command card and radial technology menu. Leave the codex alone.
        siege=load('upgrade','upgrade_unit_war_elephant_ballista_4_sul_ha_tug')
        info=bag.find("group[@name='ui_info']")
        slot="template_reference[@name='ui_info_extended']"
        card=siege.find("group/group[@name='ui_info']/"+slot)
        info[list(info).index(info.find(slot))]=card
        position(card,row,col)
        field(bag,'ui_menu',resolve('menu','building_siege_upgrade'))
        position(bag.find("group[@name='ui_position']"),row,col)
    else:
        position(bag,row,col)
    bind_grid(bag,row,col,TECH[slug])
    ui(bag,(title,kind,description),icon)
    req=bag.find("list[@name='requirements']")
    req[:]=[requirement(AGES[age],display=False),requirement(ref('upgrade','pt_'+name),False,index=1)]
    if slug=='organ_gun':field(req[1],'include_queued','True')
    if previous:req.append(requirement(previous,index=2))
    if name in T:field(bag,'ActionTree_OpeningBranch','')
    EXTRA[producer].append(name)
def technologies():
    for key,(title,producer,age,f,w,g,desc) in T.items():
        slot={'aljubarrota_marksmen':1,'ordenanca_drill':2,'feitoria_trade_routes':3,'royal_charters':4,
              'montante':2,'light_cavalry_charter':1,'nau_broadsides':5}[key]
        research(key,age,(f,w,g),60,title,'Unique Technology',desc,'technology\\pt_'+key,producer,3,slot)
    for name in ['ordenanca_ready','cap_reached']:
        donor='upgrade_outpost_arrowslits' if name=='ordenanca_ready' else 'upgrade_unit_archer_3'
        root=single(clone('upgrade',donor,'pt_'+name))
        upgrade_identity(root,name)
        for tag in ['food','wood','stone','gold','time_seconds']:field(root,tag,0)
        field(root,'ActionTree_OpeningBranch','')
        root.find(".//list[@name='requirements']")[:]=[]
    for key,(_,cost,speed,first,stats) in units.ROSTER.items():
        if first==1:continue
        for i in range(first+1,first+len(stats)):
            base=125 if i==3 else 350 if i==first+1 else 700
            fg=50 if i==3 else 150 if i==first+1 else 300
            title=('Veteran ' if i==3 else 'Elite ')+U[key][0]
            research('upgrade_'+key+'_'+str(i),i,(0,fg,base) if key=='organ_gun' else (fg,0,base),
                30 if i==first+1 else 60,title,'Unit Upgrade','Upgrade all '+U[key][0]+' units to '+title+'.',
                'technology\\pt_upgrade_'+key+'_'+str(i),PRODUCERS[key],2,SLOTS[key],
                ref('upgrade','pt_upgrade_'+key+'_'+str(i-1)) if i>first+1 else None)

def ability_data():
    for key,(title,cd,desc) in A.items():
        donor='regicide_king_sprint' if cd else 'mass_heal_passive_abb_ha_01'
        if key=='feitoria_influence':donor='tower_outpost_alert_aura_nrm'
        root=single(clone('abilities',donor,'pt_'+key))
        bag=root.find('group')
        field(bag,'entity_tree','')
        field(bag,'recharge_time',cd)
        field(bag,'hotkey_binding','')
        field(bag,'hotkey_name','')
        field(bag,'ui_ability_can_display','True')
        for table in bag.findall("list[@name='requirements']"):table[:]=[]
        if cd:
            bell=key=='bell_of_the_feitoria'
            if bell:
                # SCAR handles the ten-second effect. Use a stationary building's
                # casting rules without its immunity tree or player-wide timer.
                building=load('abilities','building_immunity_chi_ha_01').find('group')
                for name in ('validate_actions','squad_caster','disable_when_active',
                             'pending_ability_out_of_range_behaviour','can_be_interrupted'):
                    field(bag,name,building.find(f"*[@name='{name}']").get('value'))
            col=2 if bell else 1
            position(bag,1,col)
            bind_grid(bag,1,col,'ability_fortify_ribauldequin_fre' if bell else 'ability_king_sprint')
            field(bag,'ui_group_cast_type','multi')
            field(bag,'ui_combine_type','union')
        elif key=='feitoria_influence':
            # SCAR owns the buff. Display its center-based six-tile radius only.
            position(bag,-1,-1)
            field(bag,'icon_name','influence_buff')
            field(bag,'range',24)
            field(bag,'use_simbox_to_simbox_range','False')
            field(bag,'ui_range_reticule_shows_while_active','True')
            field(bag,'ui_range_reticule_first_caster_only','False')
        else:
            sword=key=='montante_passive'
            position(bag,-1,-1)
            field(bag,'range',0 if sword else 8)
            if sword:field(bag,'icon_name',r'technology\pt_montante')
            if key=='healing_strike':
                # The Abbey King's entity passive previews its reticule on hover.
                # Keep our own icon, two-tile range and on-hit script.
                king=load('abilities','abbey_of_kings_king_heal_aura_smaller_eng').find('group')
                position(bag,1,2)  # Vow occupies the first column.
                for tag in ('ui_range','ui_reticule','ui_range_reticule_shows_while_active',
                            'ui_range_reticule_can_cast_only','ui_range_reticule_first_caster_only',
                            'validate_actions'):
                    field(bag,tag,king.find(f"*[@name='{tag}']").get('value'))
                field(bag,'use_simbox_to_simbox_range','False')
            # Remove the donor's localized mass-heal formatter.
            for formatter in bag.iter('template_reference'):
                if formatter.get('name')=='help_text_formatter':
                    formatter[:]=[]
                    formatter.set('value','')
        ui(bag,(title,'Active Ability' if cd else 'Passive Ability',desc),'ability\\pt_'+key if cd else None)
def abilities(root,keys,building=False,*,scuttle=False):
    part=units._ext(native,root,'ability' if building else 'squad_ability')
    table=part.find("list[@name='abilities']")
    if table is None:table=ET.SubElement(part,'list',name='abilities')
    if building:
        keys=[*keys,'feitoria_influence']
        table.set('overrideParent','True')
        commands={'hold_return_to_work','town_center_town_bell'}
        if scuttle:commands.add('core_building_scuttle')
        table[:]=[v for v in ext(load('ebps','building_town_center'),'ability_ext').find('list')
                  if v.get('value','').split('\\')[-1] in commands]
    donor=[v for s in ('unit_knight_3_hre','unit_spearman_2_mal','unit_naval_combat_warship_4') for v in ext(load('sbps',s),'squad_ability_ext').find('list')]
    for key in keys:
        new=deepcopy(next(el for el in donor if not any(a.get('List.ItemID')==el.get('List.ItemID') for a in table)))
        new.set('value',ref('abilities','pt_'+key))
        new.set('List.ListAction','Append')
        table.append(new)
def montante_tiers():
    """Use the Musofadi secondary tier group for existing troops and gate new recruits."""
    unlock=ref('upgrade','pt_montante')
    elite=resolve('upgrade','upgrade_unit_manatarms_4')
    for age in (3,4):
        base=f'pt_manatarms_{age}'
        stem=f'pt_montante_{age}'
        ordinary=created['sbps',base]
        upgraded=single(clone('sbps',sources['sbps',base],stem))
        loadout=ext(upgraded,'squad_loadout_ext')
        field(loadout,'type',ref('ebps',stem))
        abilities(upgraded,['montante_passive'])
        for squad in (ordinary,upgraded):
            part=units._ext(native,squad,'squad_requirement')
            req=deepcopy(ext(load('sbps',f'unit_manatarms_{age}'),'squad_requirement_ext').find('list'))
            req.set('overrideParent','True')
            req.append(requirement(unlock,present=squad is upgraded))
            part.append(req)
        # Both routes, Elite first or Montante first, converge on the same pair.
        original=ext(created['ebps',base],'tier_ext').find('list')
        converted=ext(created['ebps',stem],'tier_ext').find('list')[0]
        branch=deepcopy(ext(load('ebps',f'unit_gbeto_{age}_mal'),'tier_ext').find('list')[1])
        assert len(branch)==len(converted)==5-age
        for i,row in enumerate(branch):
            field(row,'attachments',converted[i].find("instance_reference[@name='attachments']").get('value'))
            field(row,'statetree_tier_requirements_pbg',elite if i else unlock)
            for key,cat in [('entity','ebps'),('squad','sbps')]:
                name='statetree_tier_pgb_upgrade_target_'+key
                target=ref(cat,f'pt_montante_{age+i}')
                field(row,name,target)
                if i:field(converted[i],name,target)
        original.append(branch)
        for producer in ('barracks','guimaraes'):
            rows=ext(created['ebps','pt_'+producer],'spawner_ext').find("list[@name='spawn_items']")
            item,=[r for r in rows if r.find("instance_reference[@name='squad']").get('value')
                   in (sources['sbps',base],ref('sbps',base))]
            new=deepcopy(item)
            new.attrib.pop('List.ParentItemID',None)
            new.set('List.ListAction','Append')
            new.set('List.ItemID','-1401083285' if age==3 else '-26274541')
            field(new,'squad',ref('sbps',stem))
            rows.append(new)

def tier(key,i):
    return AGES[i] if key=='ordenanca' else ref('upgrade',f'pt_upgrade_{key}_{i}')
def squad_info(squad):
    # Sparse overrides must retain both native list identities.
    part=units._ext(native,squad,'squad_ui')
    races=part.find("list[@name='race_list']")
    if races is None:
        parent=squad.find("instance_reference[@name='parent_pbg']").get('value')
        inherited=next(ext(root,'squad_ui_ext') for root in lineage('sbps',parent)
                       if ext(root,'squad_ui_ext') is not None)
        row,=inherited.find("list[@name='race_list']")
        item=row.get('List.ItemID')
        races=ET.SubElement(part,'list',name='race_list')
        race=ET.SubElement(races,'group',{'name':'race_data','List.ItemID':item,'List.ParentItemID':item})
        ET.SubElement(race,'group',name='info')
    race,=races
    return race.find("group[@name='info']")

def unit_cards(squad,entity,key,stem,triple):
    info=squad_info(squad)
    # Keep localization IDs stable regardless of the donor's field order.
    title,kind,desc=triple
    fields=(('extra_text','locstring',loc(kind)),('help_text','locstring',loc(desc)),
            ('screen_name','locstring',loc(title)),('icon_name','file','unit\\'+stem),
            ('selection_group','string','pt_'+key))
    for card in (info,units._ext(native,entity,'ui')):
        for name,tag,value in fields:
            node=card.find(f"{tag}[@name='{name}']")
            if node is None:node=ET.SubElement(card,tag,name=name)
            node.attrib.update(value=value,overrideParent='True')
            if tag=='locstring':node.set('mod',GUID)
    if info.find("string[@name='hotkey_name']") is None:
        ET.SubElement(info,'string',name='hotkey_name',value='')
    row,col=training_slot(key)
    field(info,'hotkey_name',GRID[row-1][col-1])
def set_units():
    for key,(_,_,_,first,stats) in units.ROSTER.items():
        last=first+len(stats)-1
        for i in range(first,last+1):
            stem=f'pt_{key}_{i}'
            s=created['sbps',stem]
            e=created['ebps',stem]
            title,kind,desc=U[key]
            if key=='ordenanca':desc=desc.format(age=i)
            if i>first and key!='ordenanca':title=('Veteran ' if i==3 else 'Elite ')+title
            unit_cards(s,e,key,stem,(title,kind,desc))
            # HRE Knights inherit the entire extension. Resolve the real
            # parent item before replacing its contents with our requirements.
            units._ext(native,s,'squad_requirement')
            req=replace_ext(s,ext(load('sbps','unit_archer_2'),'squad_requirement_ext')).find('list')
            req[:]=[]
            if i>1:req.append(requirement(AGES[i] if i==first else tier(key,i),display=i!=first))
            if i<last:req.append(requirement(tier(key,i+1),False,index=1))
            if key=='ordenanca':req.append(requirement(ref('upgrade','pt_ordenanca_ready'),entity=True,display=False))
            if key=='knight_of_christ':abilities(s,['vow_of_the_order'])
            if key=='war_nau':abilities(s,['anchored_broadside'])
            part=ext(e,'tier_ext')
            if part is None:continue
            group=part.find('.//list[@name="tier_group"]')
            if group is None or not len(group):continue
            original=list(group)
            group[:]=original[:1]
            template=ext(load('ebps','unit_spearman_1_fre'),'tier_ext').find('.//list[@name="tier_group"]')
            for j in range(i+1,last+1):
                # The Knight already overrides a parent tier. The Ribauldequin
                # has just one inherited tier, so add its Elite row explicitly
                # as in unit_bedcrossbow_3_jin. Replaced lists use plain rows.
                if group.get('List.ParentItemID') and j-i<len(original):
                    t=original[j-i]
                    assert t.get('List.ParentItemID')
                else:
                    t=deepcopy(template[j-1])
                    if group.get('List.ParentItemID'):t.set('List.ListAction','Append')
                nxt=f'pt_{key}_{j}'
                target=ext(created['ebps',nxt],'tier_ext')
                attachment=target.find('.//instance_reference[@name="attachments"]') if target is not None else None
                field(t,'attachments',attachment.get('value') if attachment is not None else '')
                field(t,'statetree_tier_requirements_pbg',tier(key,j))
                for cat,typ in [('ebps','entity'),('sbps','squad')]:
                    field(t,'statetree_tier_pgb_upgrade_target_'+typ,ref(cat,nxt))
                group.append(t)



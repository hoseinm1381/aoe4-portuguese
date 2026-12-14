"""Portuguese construction menus, landmarks and native production queues."""
from progression import *
from defenses import defenses
def building(key):return created['ebps','pt_'+key]
def countname(item,key):
    return item.find(f"*[@name='{key}']").get('value').split('\\')[-1]
def transplant(root,source):
    """Keep the receiver's list identity, appending only genuinely new extensions."""
    kind=source.get('value').split('\\')[-1]
    part=replace_ext(root,source)
    path=root.find("./instance_reference[@name='parent_pbg']").get('value')
    parent=next((ext(b,kind) for b in lineage('ebps',path) if ext(b,kind) is not None),None)
    part.attrib.pop('List.ListAction',None)
    if parent is None:
        part.attrib.pop('List.ParentItemID',None)
        part.set('List.ListAction','Append')
    else:
        for key in ('List.ItemID','List.ParentItemID'):part.set(key,parent.get('List.ItemID'))
    return part
def remove(root,kind):
    part=ext(root,kind)
    if part is not None:root.find('list').remove(part)
def clean(root):
    single(root)
    for e in list(root.find('list')):
        kind=e.get('value','').split('\\')[-1]
        if kind in ('district_generator_ext','district_bonuses_ext','action_apply_ext'):
            root.find('list').remove(e)
            continue
        for table in e.iter('list'):
            for node in list(table):
                val=node.get('value','')
                if node.tag=='instance_reference' and node.get('name') in ('ability','upgrade') and (val.endswith('_fre') or '\\french\\' in val) and val not in MAP:
                    table.remove(node)
        for t in e.iter('state_tree_node'):
            if '_fre' in t.get('value','') and 'influence' in t.get('value',''):
                t.set('value','')
def give_tech(key):
    root=building(key)
    if not EXTRA[key]:return
    if key=='feitoria':
        part=transplant(root,ext(load('ebps','building_unit_infantry'),'upgrade_ext'))
        part.find("list[@name='standard_upgrades']")[:]=[]
    else:
        part=ext(root,'upgrade_ext')
        if part is None:
            parent=root.find("./instance_reference[@name='parent_pbg']").get('value')
            part=transplant(root,ext(load('ebps',parent),'upgrade_ext'))
    table=part.find("list[@name='standard_upgrades']")
    pool=ext(load('ebps','building_tech_university'),'upgrade_ext').find("list[@name='standard_upgrades']")
    for tech in EXTRA[key]:
        item=deepcopy(next(v for v in pool if v.get('List.ItemID') not in {u.get('List.ItemID') for u in table}))
        item.attrib.update(value=ref('upgrade','pt_'+tech),overrideParent='True')
        item.set('List.ListAction','Append')
        table.append(item)
def queue(key):
    root=building(key)
    if key=='feitoria':transplant(root,ext(load('ebps','building_town_center'),'spawner_ext'))
    table=ext(root,'spawner_ext').find("list[@name='spawn_items']")
    table.set('overrideParent','True')
    if key=='feitoria':table[:]=[]
    for node in list(table):
        donor=countname(node,'squad')
        if donor.startswith(('unit_knight_','unit_handcannon_','unit_ribauldequin_','unit_naval_galleass_')):
            table.remove(node)
    pool=[]
    for donor in ['building_unit_infantry_control_fre','building_unit_cavalry_control_fre','building_unit_ranged_control_fre','building_unit_siege_control_fre']:
        pool.extend(ext(load('ebps',donor),'spawner_ext').find("list[@name='spawn_items']"))
    for slug,producer in PRODUCERS.items():
        if producer!=key:continue
        _,_,_,first,values=units.ROSTER[slug]
        for i in range(first,first+len(values)):
            item=deepcopy(next(n for n in pool if n.get('List.ItemID') not in {v.get('List.ItemID') for v in table}))
            item.set('comment',slug+' '+str(i))
            field(item,'squad',ref('sbps',f'pt_{slug}_{i}'))
            field(item,'linked',tier(slug,i+1) if i+1<first+len(values) and slug!='ordenanca' else '')
            field(item,'hotkey_binding','')
            position(item,3 if key=='dock' else 1,2 if key=='dock' else SLOTS[slug])
            table.append(item)
def villager():
    vill=created['sbps','pt_villager']
    groups=ext(vill,'squad_engineer_ext').find('list')
    table=groups[0].find("list[@name='construction_items']")
    item=deepcopy(groups[1].find("list[@name='construction_items']")[0])
    field(item,'ebp',ref('ebps','pt_feitoria'))
    field(item,'hotkey_binding','')
    for name in ['associated_ebps','alternate_ebps','additional_requirements']:
        for v in item.findall(f"./list[@name='{name}']"):v[:]=[]
    taken={(int(v.find('group')[0].get('value')),int(v.find('group')[1].get('value'))) for v in table}
    row,col=next((i,j) for i in (1,2,3,4) for j in range(1,6) if (i,j) not in taken)
    position(item,row,col)
    item.set('comment','Feitoria')
    table.append(item)
def fort(root,key):
    base=load('ebps','building_town_center')
    for kind in ['combat_ext','hold_ext','resource_drop_off_ext','statemodel_ext','interactive_object_ext']:
        transplant(root,ext(base,kind))
    if key=='feitoria':
        cost=transplant(root,ext(base,'cost_ext'))
        for k,v in dict(food=0,wood=250,stone=0,gold=50,time_seconds=60).items():field(cost,k,v)
        units._set(ext(root,'health_ext'),'hitpoints',1750)
        req=transplant(root,ext(base,'requirement_ext'))
        cap=requirement(ref('upgrade','pt_cap_reached'),False,False)
        cap.find("locstring[@name='ui_name']").attrib.update(
            value=loc('Feitoria build limit reached. Limit of 1 per Age, plus 2 with Royal Charters.'),
            mod=GUID,overrideParent='True')
        req.find("list[@name='requirement_table']")[:]=[cap]
    abilities(root,['bell_of_the_feitoria'],True)
    defenses(native,root)
    from placement import placement
    placement(native,root)
def castle_roles():
    # Official French file names still imply the old ages. Preserve the actual
    # opening requirements and parent IDs while moving the castle kit.
    palmela,sintra=building('palmela'),building('sintra')
    tower,school=deepcopy(sintra),deepcopy(palmela)
    for target,profile in ((palmela,tower),(sintra,school)):
        for kind in ['combat_ext','hold_ext','trigger_volume_ext','sight_ext','hit_object_ext',
                     'interactive_object_ext','spawner_ext','upgrade_ext','tier_ext',
                     'building_presentation_ext','audio_ext','site_ext']:
            remove(target,kind)
            source=ext(profile,kind)
            if source is not None and kind!='spawner_ext':transplant(target,source)
        # The French visuals contain only overrides. Keep the complete native
        # landmark animator and visibility flags when changing the donor's age.
        parent=load('ebps',target.find("instance_reference[@name='parent_pbg']").get('value'))
        actor=transplant(target,ext(parent,'entity_blueprint_ext'))
        for override in ext(profile,'entity_blueprint_ext'):
            field(actor,override.get('name'),override.get('value'))
        ext(target,'tier_ext').find("list[@name='tier_group_list']").set('overrideParent','True')
        # Inherit the normal landmark completion tree in place of the other
        # building's French bonus callback. Only Palmela has a range preview.
        remove(target,'construction_ext')
        if target is palmela:
            construction=transplant(target,ext(parent,'construction_ext'))
            for tag in ('ui_range','query_weapon_for_range_ui'):
                field(construction,tag,ext(tower,'construction_ext').find(f"*[@name='{tag}']").get('value'))
    for target,age,types in ((palmela,2,('castle','has_default_building_weapons','town_bell_target','defensive_structure')),
                             (sintra,3,('research_building',))):
        typ=transplant(target,ext(load('ebps',f'building_wonder_age{age}'),'type_ext'))
        for profile in (tower,school):
            for row in ext(profile,'type_ext').findall('list'):
                table=typ.find("list[@name='"+row.get('name')+"']")
                if table is not None:
                    for item in row:
                        if item.get('value') in types:table.append(deepcopy(item))
def landmark_schema(key,age,role):
    """Preserve landmark lifecycle keys and the native drop-off or relic counters."""
    name='pt_'+key+'_schema'
    base=single(clone('statemodel_schema',f'statemodel_schema/buildings/wonder_age{age}',name))
    donor=load('statemodel_schema','statemodel_schema/buildings/'+role)
    for table in donor.find('group'):
        if table.tag!='list':continue
        target=base.find("group/list[@name='"+table.get('name')+"']")
        if target is None:continue
        def property_key(v):
            enum=v.find('enum')
            return v.get('value') if enum is None else enum.get('value')
        seen={property_key(v) for v in target}
        for v in table:
            if property_key(v) not in seen:
                target.append(deepcopy(v))
                seen.add(property_key(v))
    part=transplant(building(key),ext(load('ebps','building_wonder_age'+str(age)),'statemodel_ext'))
    field(part,'schema',ref('statemodel_schema',name))
def roles():
    castle_roles()
    for key,role in ROLES.items():
        root=building(key)
        remove(root,'ability_ext')
        if role!='keep':
            base=building(role)
            if ext(base,'spawner_ext') is not None:transplant(root,ext(base,'spawner_ext'))
            upgrades=ext(base,'upgrade_ext')
            if upgrades is None:upgrades=ext(load('ebps',base.find("./instance_reference[@name='parent_pbg']").get('value')),'upgrade_ext')
            if upgrades is not None:transplant(root,upgrades)
        if key=='alcobaca':
            source=load('ebps','building_unit_religious')
            remove(root,'statemodel_ext')
            for kind in ('interactive_object_ext','ability_ext'):
                if ext(source,kind) is not None:transplant(root,ext(source,kind))
        if key=='aveiro':fort(root,key)
        typ=ext(root,'type_ext')
        for e in typ.iter('enum'):
            if e.get('value')=='stable' and key=='guimaraes':e.set('value','barracks')
        if key in ('aveiro','alcobaca'):
            donor=ext(load('ebps','building_town_center' if key=='aveiro' else 'building_unit_religious'),'type_ext')
            for row in donor.findall('list'):
                table=typ.find("list[@name='"+row.get('name')+"']")
                if table is not None:
                    for e in row:
                        if e.get('value') in ('relic_dropoff','resource_drop_off','land_food_deposit_4_by_4','town_bell_target','has_default_building_weapons') and e.get('value') not in {v.get('value') for v in table}:
                            table.append(deepcopy(e))
def buildings():
    for key in [*BUILDINGS,'feitoria']:clean(building(key))
    for key in ('mill','mining_camp','lumber_camp'):
        # Restore the common 50 Wood cost and the French Dark Age attachment.
        remove(building(key),'cost_ext')
        for node in building(key).iter('instance_reference'):
            value=node.get('value','')
            if node.get('name')=='attachments' and value.endswith('_eng'):
                node.set('value',resolve('attachments',value.split('\\')[-1][:-4]+'_fre'))
    # French university omits Biology in favour of Royal Bloodlines.
    transplant(building('university'),ext(load('ebps','building_tech_university'),'upgrade_ext'))
    for e in ext(building('aveiro'),'type_ext').iter('list'):
        for v in list(e):
            if v.get('value') in ('market_fre_discount','market_keybinding','trade_post'):e.remove(v)
    for cat,name in list(created):
        if cat=='sbps' or (cat=='ebps' and name[3:] not in BUILDINGS):single(created[cat,name])
        for table in created[cat,name].iter('list'):
            for node in list(table):
                if node.get('value','').endswith(('\\market_passive_gold_generation_fre','\\inspired_infantry_hre')):
                    table.remove(node)
    villager()
    for key in set(PRODUCERS.values()):
        queue(key)
        give_tech(key)
    fort(building('feitoria'),'feitoria')
    roles()
    landmark_schema('aveiro',1,'town_center')
    landmark_schema('alcobaca',2,'unit_religious')
    for key,triple in B.items():
        root=building(key)
        if key=='feitoria':transplant(root,ext(load('ebps','building_town_center'),'ui_ext'))
        part=ext(root,'ui_ext')
        if part is None:
            parent=root.find("./instance_reference[@name='parent_pbg']").get('value')
            part=transplant(root,ext(load('ebps',parent),'ui_ext'))
        ui(part,triple,'building\\pt_'+BIC[key])



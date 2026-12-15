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
            position(item,*training_slot(slug))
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
def aveiro_ui(root,base):
    # The Chamber of Commerce donor still advertises French market tiers.
    # Inherit the landmark's empty district and group, keeping its decorators
    # (including garrison occupancy) and using the normal drop-off panel.
    panel=ext(root,'ui_ext')
    for item in list(panel):
        if item.get('name') in ('district_info','selection_group','help_text_formatter'):
            panel.remove(item)
    template=ext(base,'ui_ext').find("string[@name='selection_datatemplate']")
    field(panel,'selection_datatemplate',template.get('value'))
def fort(root,key):
    base=load('ebps','building_town_center')
    if key=='aveiro':aveiro_ui(root,base)
    for kind in ['combat_ext','hold_ext','resource_drop_off_ext','statemodel_ext','interactive_object_ext']:
        transplant(root,ext(base,kind))
    if key=='feitoria':
        cost=transplant(root,ext(base,'cost_ext'))
        for k,v in dict(food=0,wood=250,stone=0,gold=50,time_seconds=60).items():field(cost,k,v)
        units._set(ext(root,'health_ext'),'hitpoints',1750)
        req=transplant(root,ext(base,'requirement_ext'))
        cap=requirement(ref('upgrade','pt_cap_reached'),False,False)
        cap.find("locstring[@name='ui_name']").attrib.update(
            value=loc('Feitoria limit reached (+1 per Age, +2 with Royal Charters)'),
            mod=GUID,overrideParent='True')
        req.find("list[@name='requirement_table']")[:]=[cap]
    abilities(root,['bell_of_the_feitoria'],True)
    defenses(native,root)
    from placement import placement
    placement(native,root)
    if key=='aveiro':
        # Use the shared housing landmark completion tree. Leave age-up,
        # placement and death on the Feudal landmark and omit TC civ actions.
        donor=ext(load('ebps','building_landmark_age2_westminster_palace_eng'),'construction_ext')
        callbacks=donor.find("group[@name='on_construction_complete_state_tree_refs']")
        construction=ext(root,'construction_ext')
        assert construction.find("group[@name='on_construction_complete_state_tree_refs']") is None
        construction.append(deepcopy(callbacks))
def palmela_defenses(root):
    keep=load('ebps','building_defense_keep')
    units._set(ext(root,'health_ext'),'hitpoints',4000)
    combat=transplant(root,ext(keep,'combat_ext'))
    slots=combat.find("list[@name='hardpoints']")
    assert len(slots)==27
    # Creation is foundation placement. Keep every hardpoint dormant until
    # the combined landmark/Keep completion tree enables the default arrows.
    assert all(s.find("bool[@name='initialize_weapons_on_creation']").get('value')=='False' for s in slots)
    tower=load('ebps','building_landmark_age3_spassakaya_tower_control_rus')
    # The campaign variant uses the common tree without the Rus bonus.
    donor=ext(tower.find("variant[@name='campaign']"),'construction_ext')
    callback='while_construction_complete_entity_state_tree_ref'
    tree=donor.find(f"group[@name='on_construction_complete_state_tree_refs']/string[@name='{callback}']").get('value')
    assert tree==r'building_construction_complete\buildings\landmark_keep_construction_complete'
    field(ext(root,'construction_ext'),callback,tree)
    transplant(root,ext(keep,'hold_ext'))
    # Valdemar Castle appends the common Keep tree to the Age II landmark's
    # inherited action list. Preserve the parent list and the age-up callback.
    example=load('ebps','building_landmark_age2_valdemar_castle_vik')
    actions=deepcopy(ext(example,'action_apply_ext'))
    assert actions.find("list/group/string").get('value')==r'building_action_apply\buildings\keep_action_apply'
    root.find("list[@name='extensions']").append(actions)
    upgrades=transplant(root,ext(keep,'upgrade_ext'))
    table=upgrades.find("list[@name='standard_upgrades']")
    table.set('overrideParent','True')
    table[:]=[item for item in table if item.get('value') in
              (resolve('upgrade','upgrade_keep_springald'),resolve('upgrade','upgrade_keep_cannon'))]
    assert len(table)==2
    panel=ext(root,'ui_ext')
    panel.remove(panel.find("template_reference[@name='help_text_formatter']"))
    panel.append(deepcopy(ext(example,'ui_ext').find("bool[@name='use_construction_range_on_selection']")))
def sintra_palace(root,parent):
    # Keep the Palace of Swabia's model, outskirts, scaffold, scale and site
    # together. Do not copy its Town Center gameplay or age-up bonuses.
    palace=load('ebps','building_landmark_age3_hohenzollern_castle_hre')
    assert palace.find("instance_reference[@name='parent_pbg']").get('value')==resolve('ebps','building_wonder_age3')
    for kind in ('entity_blueprint_ext','tier_ext','building_presentation_ext','site_ext','hit_object_ext'):
        transplant(root,ext(palace,kind))
    ext(root,'tier_ext').find("list[@name='tier_group_list']").set('overrideParent','True')
    # Use the full landmark preview and allow clicks on the footprint as
    # well as the model, as on the native Matsuri building.
    panel=transplant(root,ext(parent,'ui_ext'))
    panel.remove(panel.find("locstring[@name='help_text']"))  # localized by bind()
    field(panel,'telemetry_name','Sintra Palace')
    field(panel,'decorator_height',ext(palace,'ui_ext').find("float[@name='decorator_height']").get('value'))
    method=ext(load('ebps','building_econ_matsuri_jpn_ha_sen'),'ui_ext')
    field(panel,'selection_method',method.find("enum[@name='selection_method']").get('value'))
    university=ext(load('ebps','building_tech_university'),'ui_ext')
    field(panel,'selection_datatemplate',university.find("string[@name='selection_datatemplate']").get('value'))
    # Hisar Academy adds the two University types to this same age parent.
    academy=load('ebps','building_landmark_age3_madrasa_e_firoz_sul')
    types=deepcopy(ext(academy,'type_ext'))
    types.remove(types.find("list[@name='race_type_list']"))
    remove(root,'type_ext')
    root.find("list[@name='extensions']").append(types)
def castle_roles():
    # Official French file names still imply the old ages. Preserve the actual
    # opening requirements and parent IDs while moving the castle kit.
    palmela,sintra=building('palmela'),building('sintra')
    tower=deepcopy(sintra)
    for target in (palmela,sintra):
        for kind in ['combat_ext','hold_ext','trigger_volume_ext','sight_ext','hit_object_ext',
                     'interactive_object_ext','spawner_ext','upgrade_ext','tier_ext',
                     'building_presentation_ext','audio_ext','site_ext']:
            remove(target,kind)
            source=ext(tower,kind)
            if target is palmela and source is not None and kind!='spawner_ext':transplant(target,source)
        parent=load('ebps',target.find("instance_reference[@name='parent_pbg']").get('value'))
        if target is palmela:
            # The French visuals contain only overrides. Keep the full
            # landmark animator and visibility flags at the new age.
            actor=transplant(target,ext(parent,'entity_blueprint_ext'))
            for override in ext(tower,'entity_blueprint_ext'):
                field(actor,override.get('name'),override.get('value'))
            ext(target,'tier_ext').find("list[@name='tier_group_list']").set('overrideParent','True')
        else:
            sintra_palace(target,parent)
        # Inherit the normal landmark completion tree in place of the other
        # building's French bonus callback. Only Palmela has a range preview.
        remove(target,'construction_ext')
        construction=transplant(target,ext(parent,'construction_ext'))
        if target is palmela:
            for tag in ('ui_range','query_weapon_for_range_ui'):
                field(construction,tag,ext(tower,'construction_ext').find(f"*[@name='{tag}']").get('value'))
    palmela_defenses(palmela)
    typ=transplant(palmela,ext(load('ebps','building_wonder_age2'),'type_ext'))
    for row in ext(tower,'type_ext').findall('list'):
        table=typ.find("list[@name='"+row.get('name')+"']")
        if table is not None:
            for item in row:
                if item.get('value') in ('castle','has_default_building_weapons','town_bell_target','defensive_structure'):
                    table.append(deepcopy(item))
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
def alcobaca_monastery(root):
    source=load('ebps','building_unit_religious')
    cathedral=load('ebps','building_landmark_age2_bamberg_cathedral_hre')
    # The French spawner overrides one inherited row. A landmark has no
    # monastery parent, so it needs the full command, hotkey and queue.
    spawn=transplant(root,ext(source,'spawner_ext'))
    row,=spawn.find("list[@name='spawn_items']")
    field(row,'squad',ref('sbps','pt_monk_3'))
    # Use landmark lifecycle and ordinary relic generation. Never run the
    # French Guild Hall resource tree or the Regnitz income bonus.
    remove(root,'construction_ext')
    # The native schema composes wonder_age2 and unit_religious. Reference
    # it in the base game namespace so the Monk and the building share the
    # same capacity/count fields, including any inherited runtime defaults.
    state=ext(root,'statemodel_ext')
    field(state,'schema',resolve('statemodel_schema','landmark_age2_religious'))
    # Both use the same Age II landmark footprint and rig. Pair the
    # cathedral with its own scaffolding, outskirts and native scale.
    actor=ext(root,'entity_blueprint_ext')
    actor.remove(actor.find("*[@name='animator_scale']"))
    for kind in ('tier_ext','building_presentation_ext'):
        transplant(root,ext(cathedral,kind))
    # This native Age II landmark override already has the correct parent
    # list identity and includes the deposit_relic interaction.
    remove(root,'interactive_object_ext')
    root.find('list').append(deepcopy(ext(cathedral,'interactive_object_ext')))
    death=ext(cathedral,'health_ext').find(".//*[@name='death_action_tree']")
    field(ext(root,'health_ext'),'death_action_tree',death.get('value'))
    types=ext(root,'type_ext').find("list[@name='unit_type_list']")
    types[:]=[n for n in types if n.get('value')!='military_only_production']
    for item in ext(source,'type_ext').find("list[@name='unit_type_list']"):
        if item.get('value') in ('monastery','select_all_monastery','production_building','scar_monastery','relic_dropoff'):
            types.append(deepcopy(item))
    panel=ext(root,'ui_ext')
    panel.remove(panel.find("instance_reference[@name='district_info']"))
    field(panel,'telemetry_name','Alcobaca Monastery')
    for key in ('selection_group','selection_datatemplate'):
        panel.append(deepcopy(ext(cathedral,'ui_ext').find(f"string[@name='{key}']")))

def roles():
    castle_roles()
    for key,role in ROLES.items():
        root=building(key)
        remove(root,'ability_ext')
        if role!='keep':
            base=building(role)
            if key!='alcobaca' and ext(base,'spawner_ext') is not None:transplant(root,ext(base,'spawner_ext'))
            upgrades=ext(base,'upgrade_ext')
            if upgrades is None:upgrades=ext(load('ebps',base.find("./instance_reference[@name='parent_pbg']").get('value')),'upgrade_ext')
            if upgrades is not None:transplant(root,upgrades)
            if key=='sintra':
                ext(root,'upgrade_ext').find("list[@name='standard_upgrades']").set('overrideParent','True')
        if key=='alcobaca':alcobaca_monastery(root)
        if key=='aveiro':fort(root,key)
        typ=ext(root,'type_ext')
        for e in typ.iter('enum'):
            if e.get('value')=='stable' and key=='guimaraes':e.set('value','barracks')
        if key=='aveiro':
            donor=ext(load('ebps','building_town_center'),'type_ext')
            for row in donor.findall('list'):
                table=typ.find("list[@name='"+row.get('name')+"']")
                if table is not None:
                    for e in row:
                        if e.get('value') in ('relic_dropoff','resource_drop_off','land_food_deposit_4_by_4','town_bell_target','has_default_building_weapons') and e.get('value') not in {v.get('value') for v in table}:
                            table.append(deepcopy(e))
def buildings():
    for key in [*BUILDINGS,'feitoria']:clean(building(key))
    # Inherit the common completion trees, including paid Blacksmith
    # research. Retain donor orientation, visuals and placement settings.
    for key in ('blacksmith','guimaraes','foundry','capital','town_center','feitoria'):
        part=ext(building(key),'construction_ext')
        bonus=part.find("group[@name='on_construction_complete_state_tree_refs']")
        assert '_fre' in bonus.find('string').get('value'),key
        part.remove(bonus)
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
    from appearance import feitoria
    feitoria(building('feitoria'))
    roles()
    landmark_schema('aveiro',1,'town_center')
    for key,triple in B.items():
        root=building(key)
        if key=='feitoria':transplant(root,ext(load('ebps','building_town_center'),'ui_ext'))
        part=ext(root,'ui_ext')
        if part is None:
            parent=root.find("./instance_reference[@name='parent_pbg']").get('value')
            part=transplant(root,ext(load('ebps',parent),'ui_ext'))
        ui(part,triple,'building\\pt_'+BIC[key])



"""Read-only selection-panel descriptions. SCAR and weapons own the effects."""
import native
from native import ET, created, deepcopy, ext, load, ref, sources
from texts import A, T, BIC, ui
from units import _ext


def _card(key, title, description, icon, kind='Passive Ability'):
    # Dock has already stripped the donor tree, formatter and requirements.
    donor = ('abilities', 'pt_fishing_boats')
    target = ('abilities', 'pt_info_' + key)
    assert target not in created
    sources[target] = sources[donor]
    created[target] = deepcopy(created[donor])
    bag = created[target].find('group')
    ui(bag, (title, kind, description), icon)
    return ref(*target)


def _attach(category, stem, *cards):
    root = created[category, 'pt_' + stem]
    part = _ext(native, root, 'ability' if category == 'ebps' else 'squad_ability')
    table = part.find("list[@name='abilities']")
    if table is None:
        table = ET.SubElement(part, 'list', name='abilities')
    # Native append entries have no ParentItemID. Preserve inherited commands
    # and avoid reusing any slot already occupied on the receiving blueprint.
    slots = ext(load('ebps', 'building_unit_naval_fre'), 'ability_ext').find("list[@name='abilities']")
    used = {row.get('List.ItemID') for row in table}
    for path in cards:
        assert all(row.get('value') != path for row in table)
        slot = next(row for row in slots if row.get('List.ListAction') == 'Append'
                    and row.get('List.ItemID') not in used)
        entry = deepcopy(slot)
        entry.set('value', path)
        table.append(entry)
        used.add(entry.get('List.ItemID'))


# The real commands and landmark help already explain these effects.
RETIRED = ('guimaraes', 'alcobaca', 'palmela', 'foundry', 'sintra', 'war_nau',
           'espingardeiro', 'frontier_rider', 'organ_gun')


def researched_cards():
    from progression import requirement
    # Show each technology only where its benefit applies. Montante already
    # has its own passive on the converted Men-at-Arms.
    recipients = {
        'aljubarrota_marksmen': ('sbps', ('archer_2', 'archer_3', 'archer_4', 'crossbowman_3', 'crossbowman_4')),
        'light_cavalry_charter': ('sbps', ('horseman_2', 'horseman_3', 'horseman_4')),
        'ordenanca_drill': ('sbps', tuple(f'{prefix}ordenanca_{age}' for prefix in ('', 'reward_', 'reward_aveiro_') for age in range(1,5))),
        'feitoria_trade_routes': ('sbps', ('trader', 'trade_ship')),
        'royal_charters': ('ebps', ('feitoria',)),
        'nau_broadsides': ('sbps', ('war_nau_3', 'naval_combat_warship_4')),
    }
    for key, (category, actors) in recipients.items():
        title, producer, *_, description = T[key]
        card = _card(key, title, description, 'technology\\pt_' + key, 'Unique Technology')
        bag = created['abilities', 'pt_info_' + key].find('group')
        req = bag.find("list[@name='requirements']")
        req[:] = [requirement(ref('upgrade', 'pt_' + key))]
        for actor in actors:
            _attach(category, actor, card)
        if key in ('light_cavalry_charter', 'nau_broadsides'):
            _attach('ebps', producer, card)


def _tier_card(key, tier):
    # Reuse the original Age I card IDs. Higher tiers have their own localization.
    return key if tier == 1 else f'{key}_{tier}'


def _status_cards():
    from influence import RECIPIENTS
    from progression import field, requirement
    # Native usage_and_display checks the individual actor's completed upgrade.
    # This also works on squad commands (Ottoman Grand Galley production).
    targets = {
        'guard': ('sbps', ('ordenanca', 'reward_ordenanca', 'reward_aveiro_ordenanca'), range(1, 5)),
        'marks': ('sbps', ('archer', 'crossbowman'), range(2, 5)),
        'vow_of_the_order': ('sbps', ('knight_of_christ', 'reward_knight_of_christ'), (3, 4)),
        'anchored_broadside': ('sbps', ('war_nau',), (3,)),
        'bell_of_the_feitoria': ('ebps', ('feitoria', 'aveiro'), (None,)),
        'health': ('ebps', tuple(name[3:] for name in RECIPIENTS), (None,)),
    }
    # Empty extension copied only onto infantry and cavalry that lack one.
    empty = ext(load('ebps', 'unit_archer_2_nrm'), 'upgrade_ext')
    assert empty.get('List.ListAction') == 'Append'
    for key, (category, names, tiers) in targets.items():
        source = ('upgrade', 'pt_ordenanca_ready')
        marker = ('upgrade', 'pt_status_' + key)
        sources[marker] = sources[source]
        gate = created[marker] = deepcopy(created[source])
        for tag, value in (('ui_event_cue', 'False'), ('hotkey_binding', ''), ('hotkey_name', '')):
            field(gate, tag, value)
        cards = {}
        for tier in tiers:
            label = _tier_card(key, tier) if key == 'guard' else key
            card = ('abilities', 'pt_info_' + label)
            req = created[card].find("group/list[@name='requirements']")
            req[:] = [requirement(ref(*marker), entity=True)]
            cards[tier] = ref(*card)
        for name in names:
            for tier in tiers:
                if name == 'crossbowman' and tier == 2:
                    continue
                stem = name if tier is None else f'{name}_{tier}'
                if category == 'sbps' and name != 'war_nau':
                    actor = created['ebps', 'pt_' + stem]
                    if not any(ext(parent, 'upgrade_ext') is not None
                               for parent in native.lineage('ebps', sources['ebps', 'pt_' + stem])):
                        actor.find("list[@name='extensions']").append(deepcopy(empty))
                _attach(category, stem, cards[tier])


def info_cards():
    # One passive on the individual Knight, including free Palmela rewards.
    for prefix in ('', 'reward_'):
        for tier in (3, 4):
            _attach('ebps', f'{prefix}knight_of_christ_{tier}', ref('abilities', 'pt_healing_strike'))
    for key in ('vow_of_the_order', 'anchored_broadside', 'bell_of_the_feitoria'):
        title, _, description = A[key]
        _card(key, title + ' (Active)', description, 'ability\\pt_' + key, 'Active Effect')
    for key, title, description in (
        ('marks', 'Aljubarrota Marksmen', '+2 ranged armor and +15% attack speed.'),
        ('health', 'Feitoria Influence', '+40% maximum Health.'),
    ):
        _card(key, title + ' (Active)', description + ' Within range of a Feitoria or Aveiro Saltworks.',
              'influence_buff' if key == 'health' else 'ability\\pt_aura_' + key, 'Active Effect')
    for key, start in (('feitoria', 20), ('aveiro', 40)):
        description = (f'Starts at {start} resources per minute. Every 10 resources deposited '
                       'add 0.5 per minute, up to 150 before bonuses. Half is Gold, a quarter '
                       'Food and a quarter Wood. Permanently gains an arrow at 50, 100 and '
                       '150 base income.')
        income = _card(key, 'Feitoria Income', description, 'building\\pt_' + BIC[key])
        _attach('ebps', key, income)

    _attach('sbps', 'fishing_boat', ref('abilities', 'pt_fishing_boats'))
    _attach('sbps', 'scout', _card('scout', 'Age of Discovery',
                                   'Scouts and Fishing Boats gain 3 tiles of sight.',
                                   r'races\common\units\scout'))
    monteiro = _card('monteiro', 'Opening Javelin',
                     'Opens combat with a javelin that deals bonus damage against '
                     'cavalry and slows the target by 15% for 3 seconds. Further hits refresh '
                     'the duration. The slow does not stack.', r'unit\pt_monteiro_2')
    for tier in range(2, 5):
        for prefix in ('', 'reward_'):
            _attach('sbps', f'{prefix}monteiro_{tier}', monteiro)
    for tier in range(1, 5):
        bonus = f'+{tier} damage, +1 melee armor and +1 ranged armor.'
        _card(_tier_card('guard', tier), 'Feitoria Guard (Active)',
              bonus + ' Within range of a Feitoria or Aveiro Saltworks.',
              r'ability\pt_aura_guard', 'Active Effect')
        passive = _card(_tier_card('ordenanca', tier), 'Feitoria Guard',
                        'Within 6 tiles of a Feitoria or Aveiro Saltworks, gains '
                        + bonus + ' This bonus does not stack. Advances automatically each Age.',
                        f'unit\\pt_ordenanca_{tier}')
        for prefix in ('', 'reward_', 'reward_aveiro_'):
            _attach('sbps', f'{prefix}ordenanca_{tier}', passive)
    researched_cards()
    _status_cards()

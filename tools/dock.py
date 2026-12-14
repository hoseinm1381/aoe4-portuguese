"""Portuguese Dock research and the informational Fishing Boat passive."""
from native import clone, created, ext, load, ref, resolve
from progression import bind_grid, field, position, single
from texts import FISHING_BOATS, ui


def dock():
    # Chain Shot occupies the unused bottom-right cell on the naval research
    # panel. Its codex position is independent of the command card.
    research = created['upgrade', 'pt_nau_broadsides'].find('group')
    field(research, 'ui_menu', resolve('menu', 'building_naval_upgrade'))
    position(research.find("group[@name='ui_position']"), 3, 4)
    position(research.find("group[@name='ui_codex_info']/group[@name='ui_position']"), -1, -1)
    bind_grid(research, 3, 4, 'tech_upgrade_chain_shot')

    # SCAR applies the bonuses once per player. Use a zero-range building
    # passive without the donor's income tree, unlocks or numeric formatter.
    passive = single(clone('abilities', 'market_passive_gold_generation_fre', 'pt_fishing_boats'))
    bag = passive.find('group')
    field(bag, 'entity_tree', '')
    bag.find("list[@name='requirements']")[:] = []
    formatter = bag.find(".//template_reference[@name='help_text_formatter']")
    formatter[:] = []
    formatter.set('value', '')
    position(bag, 1, 1)
    ui(bag, FISHING_BOATS, r'races\common\units\fishing_boat')

    # Reuse the donor Dock's append slot so scuttle and the core aura inherit.
    source = ext(load('ebps', 'building_unit_naval_fre'), 'ability_ext')
    entry = next(node for node in source.find('list')
                 if node.get('value').endswith(r'\market_trader_resource_setting_fre'))
    entry.set('value', ref('abilities', 'pt_fishing_boats'))
    ext(created['ebps', 'pt_dock'], 'ability_ext').find("list[@name='abilities']").append(entry)

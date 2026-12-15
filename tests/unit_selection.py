"""Verify the default match's selection filters on each produced squad's lead entity."""
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from native import ASSETS, ET, GUID, ext, load, ref, sources, resolve
from roster import roster, BUILDINGS, ROLES as LANDMARKS

INSTANCES = ASSETS / "attrib/instances"
TYPES = "unit_type_list"
KEYS = "unit_type_list_selection_keybind_only"


def effective_types(path):
    """Resolve sparse child rows by item identity, including the local warship parent."""
    chain = []
    seen = set()
    while path:
        assert path not in seen, path
        seen.add(path)
        if path.startswith("ebps\\portuguese\\"):
            root = ET.parse(INSTANCES / (path + ".xml")).getroot()
        else:
            root = load("ebps", path)
        part = ext(root, "type_ext")
        if part is not None:
            chain.append(part)
        path = root.find("instance_reference[@name='parent_pbg']").get("value")
    tables = {TYPES: {}, KEYS: {}}
    parent = None
    for part in reversed(chain):
        assert part.get("List.ParentItemID") == parent, (seen, part.attrib)
        parent = part.get("List.ItemID")
        for name, rows in tables.items():
            if part.get("overrideParent") == "True":
                rows.clear()
            table = part.find(f"list[@name='{name}']")
            if table is None:
                continue
            # The official warship and Genitour serialize complete replacement
            # lists with legacy parent IDs. Only sparse lists merge by ID.
            replaced = table.get("overrideParent") == "True"
            if replaced:
                rows.clear()
            for key in table.get("removedIds", "").split(","):
                rows.pop(key.strip(), None)
            for row in table:
                key = row.attrib["List.ItemID"]
                inherited = row.get("List.ParentItemID")
                if inherited and not replaced:
                    assert inherited in rows, (seen, row.attrib)
                    del rows[inherited]
                assert key not in rows, (seen, row.attrib)
                rows[key] = row.attrib["value"]
    return set(tables[TYPES].values()), set(tables[KEYS].values())


# Restrict comparisons to selection classes. A weapon bonus or other gameplay
# trait (e.g. Frontier Rider's archer tag) must not change its selection role.
ARMY = {"military", "land_military", "included_by_military_hotkeys"}
FIELD = ARMY | {"find_non_siege_land_military"}
HORSE = FIELD | {"cavalry", "military_cavalry"}
NAVY = {"military", "naval_unit", "naval_military"}
MELEE = {"hotkey_select_melee_cavalry"}
ROLES = [
    ("spearman manatarms montante ordenanca monteiro", FIELD | {"infantry", "melee_infantry"}, set()),
    ("archer crossbowman espingardeiro", FIELD | {"infantry", "ranged_infantry"}, set()),
    ("horseman knight_of_christ", HORSE, MELEE),
    ("frontier_rider", HORSE, {"hotkey_select_ranged_cavalry"}),
    ("scout", (HORSE - {"included_by_military_hotkeys"}) | {"scout"}, MELEE),
    ("monk", {"military", "monk"}, set()),
    ("ram workshop_ram siege_tower", ARMY | {"siege"}, set()),
    ("bombard organ_gun mangonel springald trebuchet", ARMY | {"siege", "siege_range"}, set()),
    ("villager", {"worker", "villager", "WPFGUI_villager_entity"}, set()),
    ("trader", {"worker", "trade_cart", "included_by_trader_hotkeys"}, set()),
    ("fishing_boat", {"worker", "naval_unit", "naval_fishing_ship"}, set()),
    ("trade_ship", {"worker", "naval_unit", "naval_trade_ship"}, set()),
    ("naval_transport_ship", {"naval_unit", "naval_transport"}, {"military"}),
    ("naval_combat_ship naval_combat_warship naval_fireship naval_war_galley war_nau",
     NAVY, {"included_by_naval_military_hotkeys"}),
]
EXPECTED = {name: (tags, keys) for names, tags, keys in ROLES for name in names.split()}
FILTERS = set.union(*(tags for _, tags, _ in ROLES))


def buildings():
    for key, donor in BUILDINGS.items():
        current = effective_types(ref("ebps", "pt_" + key))
        if key not in LANDMARKS:
            assert current == effective_types(resolve("ebps", "building_" + donor + "_fre")), key
        else:
            assert {"landmark", "select_special_building", "wonder", "town_center_or_landmark"} <= current[0], key
    cases = {
        "feitoria": ("building_landmark_age1_cifte_minareli_medrese_ott", "pt_feitoria", {"economy_building"}),
        "aveiro": ("building_landmark_age1_cifte_minareli_medrese_ott", "pt_feitoria", {"economy_building"}),
        "guimaraes": ("building_landmark_age2_nuremberg_castle_hre", "barracks", {"barracks","military_production_building"}),
        "palmela": ("building_landmark_age3_landmarkf_mal", "keep", {"scar_keep"}),
        "foundry": ("building_landmark_age3_ecole_de_poudre_a_canon_fre", "siege", {"military_production_building","siege_workshop"}),
        "sintra": ("building_landmark_age3_madrasa_e_firoz_sul", "university", {"research_building","university"}),
        "alcobaca": ("building_unit_religious_control_fre", "monastery", {"monastery","select_all_monastery"}),
    }
    for key, (donor, group, must) in cases.items():
        stem = ref("ebps", "pt_" + key)
        tags, keys = effective_types(stem)
        native_tags, native_keys = effective_types(resolve("ebps", donor))
        assert must <= native_tags | native_keys and must <= tags | keys, (key, donor)
        assert not ({"hq","town_center","market_keybinding","stable"} & (tags | keys)), key
        panel = ext(ET.parse(INSTANCES / (stem + ".xml")), "ui_ext")
        assert panel.find("string[@name='selection_group']").get("value") == group, key
    print(f"Verified {len(BUILDINGS)+1} buildings against standard and equivalent landmark roles.")


def main():
    roster()
    buildings()
    checked = {}
    for file in sorted((INSTANCES / "sbps/portuguese").glob("*.xml")):
        squad = ET.parse(file).getroot()
        entries = ext(squad, "squad_loadout_ext").findall(".//instance_reference[@name='type']")
        # Bombards, Mangonels and Trebuchets also have a supporting cart.
        assert entries[0].get("value") == ref("ebps", file.stem), file.stem
        assert entries[0].get("mod") == GUID, file.stem
        tags, keys = effective_types(entries[0].attrib["value"])
        family = re.sub(r"_[1-4](_cw)?$", "", file.stem.removeprefix("pt_").removeprefix("reward_").removeprefix("aveiro_"))
        source = file.stem.replace("pt_reward_aveiro_", "pt_").replace("pt_reward_", "pt_").replace("pt_montante_", "pt_manatarms_")
        donor = sources["ebps", source]
        native_tags, native_keys = effective_types(donor)
        assert (tags & FILTERS, keys) == (native_tags & FILTERS, native_keys), (file.stem, donor)
        actual = (tags & FILTERS, keys)
        assert actual == EXPECTED[family], (file.stem, actual, EXPECTED[family])
        checked[file.stem] = family
    assert set(checked.values()) == set(EXPECTED), set(EXPECTED) - set(checked.values())
    print(f"Verified native selection classes for {len(checked)} squads in {len(EXPECTED)} families.")


if __name__ == "__main__":
    main()

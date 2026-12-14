"""Feitoria influence preview. SCAR owns the health bonus and overlap rules."""
from defenses import FORTS

RECIPIENTS = (
    "pt_capital", "pt_town_center", "pt_dock", "pt_house", "pt_mill", "pt_farm",
    "pt_lumber_camp", "pt_mining_camp", "pt_market", "pt_monastery", "pt_university",
    "pt_alcobaca", "pt_sintra", "pt_batalha",
)


def influence(api):
    from buildings import transplant

    # The Golden Horde pair shares palette 1. Neither generator needs a
    # requirement, a district bonus tree or a reference to another building.
    for names, donor, radius in (
        (FORTS, "building_fortified_outpost_mon_ha_gol", 8),
        (RECIPIENTS, "building_resource_pasture_mon_ha_gol", 0),
    ):
        source = api.ext(api.load("ebps", donor), "district_generator_ext")
        for name in names:
            root = api.created["ebps", name]
            generator = transplant(root, source)
            settings = {v.get("name"): v.get("value") for v in generator}
            assert settings["range_metres"] == str(radius), name
            assert settings["is_root_generator"] == str(radius > 0), name
            assert settings["district_palette_id"] == "1", name
            assert settings["generator_value"] == "0", name
            assert settings["disable_generation_on_spawn"] == "False", name
            assert len(generator.find("list[@name='requirements']")) == 0, name
            assert api.ext(root, "district_bonuses_ext") is None, name

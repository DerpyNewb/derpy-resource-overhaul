"""Mirror Derpy Resource Overhaul' files into repos/derpy-resource-overhaul, the public GitHub repo.

The workspace is the source of truth; the repo is a copy with the same layout, so every
tool's relative paths ("Modding Files/...", "tools/...") work from either root.
README.md, CHANGELOG.md, LICENSE, .gitignore and .gitattributes are written in the repo
itself and never touched here. The copying is sync_guilds_repo's.

    py tools/sync_resource_overhaul_repo.py            # copy every changed file into the repo
    py tools/sync_resource_overhaul_repo.py --check    # list drift, copy nothing; exit 1 on drift
    py tools/sync_resource_overhaul_repo.py --selftest

Then commit and push from inside the repo folder.

NOTHING OF CA'S OR GW'S IS PUBLISHED (the author's rule for every public repo from this
workspace, and asked again for this one: "without the copyright assets and icons"). No icons -
the goods' and buildings' icons are composited onto CA art - no copy of CA's
city_info_bar.twui.xml (the pack ships a patched one), and no TSV whose rows are CA's own rows
cloned out of db.pack with our key put in. The generator rebuilds all of those from the
player's own game install. `refused()` checks the manifest before anything is copied, and the
sync will not run while it reports anything.
"""
import os
import sys

import sync_guilds_repo as SG

ROOT = SG.ROOT
REPO = os.path.join(ROOT, "repos", "derpy-resource-overhaul")
_SRC = "Modding Files/source/resource_overhaul/"

# The tables gen_resource_overhaul.build() fills by cloning a vanilla row (dict(donor, key=...)):
# every column but the key is CA's. Ours are the rest - production rows, conditions, the new
# chains' set and roster junctions, prices, unit names and the loc.
CA_CLONES = ("resources_tables", "resources_to_campaign_junctions_tables",
             "cai_personality_strategic_resource_values_tables", "effects_tables",
             "building_chains_tables", "building_levels_tables",
             "building_culture_variants_tables", "pooled_resources_tables",
             "campaign_interactable_marker_infos_tables", "dilemmas_tables",
             # the Workshop's own items and traits: CA's donor rows with our key (2026-10-08)
             "ancillaries_tables", "ancillary_to_effects_tables",
             "character_traits_tables", "character_trait_levels_tables")
# Whole FILES that are CA rows with our key: the store twins of CA's production rows (2026-10-02).
# And their hold twins, negated (2026-10-08).
CA_CLONE_FILES = ("building_effects_junction_tables__derpy_more_resources_ca.tsv",
                  "building_effects_junction_tables__derpy_more_resources_hold_ca.tsv")

# Anything that is art, a built pack, a CA ui file or a binary game format never goes public.
REFUSED_EXT = (".png", ".dds", ".jpg", ".jpeg", ".webp", ".tga", ".pack", ".bin",
               ".loc", ".anim", ".rigid_model_v2", ".wem", ".twui.xml",
               ".csc")   # composite scenes: binary ESF, the vehicle and icon scenes built off CA's
# The generated route runtime embeds every campaign map's pathfinding grid, read out of CA's map
# files: game data. terrain_routes.lua is the source; build_mr_terrain_routes rebuilds the runtime.
REFUSED_FILES = ("Modding Files/pack/script/campaign/mod/derpy_more_resources_terrain_routes.lua",)


def _tsvs(root=ROOT):
    d = os.path.join(root, _SRC)
    if not os.path.isdir(d):
        return []
    return [_SRC + n for n in sorted(os.listdir(d))
            if n.endswith(".tsv") and n.split("__")[0] not in CA_CLONES and n not in CA_CLONE_FILES]


def _translation(root=ROOT):
    """The translators' kit: the guide, english.tsv and every changes_ file (the loc TSVs above, reshaped)."""
    d = os.path.join(root, _SRC, "translation")
    return [_SRC + "translation/" + n for n in sorted(os.listdir(d))] if os.path.isdir(d) else []


def manifest(root=ROOT):
    same = _tsvs(root) + ["tools/" + n for n in (
        "gen_resource_overhaul.py",            # the mod: every row, the loc, the IEE submod
        "gen_building_icons.py",            # the rare buildings' icons (output not published)
        "gen_commodity_icons.py",           # the goods' icons (output not published)
        "guess_region_commodities.py",      # the lore rules, checked against what ships
        "survey_resource_map.py",           # the startpos reader: slots, deposits, templates
        "read_vanilla_db.py",
        "read_vanilla_loc.py",
        "read_pack_index.py",
        "import_house_ancillaries.py",      # the RPFM client --pack uses
        "check_lua_undeclared.py",          # imported by it
        "sync_guilds_repo.py",              # this file's copying
        "sync_resource_overhaul_repo.py",
        "_resource_overhaul_ai_harness.lua",   # the AI builder's test, run by --selftest
        "gen_mr_ui.py",                     # the Stores panel's script and .twui.xml
        "gen_mr_emitter.py",                # its own copy of the XML emitter
        "_resource_overhaul_stores_harness.lua",   # the panel's test, run by gen_mr_ui --selftest
        "_resource_overhaul_flows_harness.lua",    # the flows script's test, run by gen_mr_ui --selftest
        "sync_derpy_hub.py",                # writes this pack's Derpy HUD hub copy
        "_hub_harness.lua",
        "gen_guilds_emitter.py",            # sync_derpy_hub builds the hub's .twui.xml with it
        "preview_guilds_panel.py",          # the .twui.xml reader both selftests use
        "preview_resource_vault.py",        # draws every Vault tab from the shipped Lua
        "read_cuf.py",                      # the preview and gen_mr_ui measure text in CA's own fonts with it
        "make_mr_vault_art.py",             # draws the Vault's dots and bar fills (output not published)
        "check_lua_api.py",                 # --pack runs it on every script
        # the trade routes on the campaign map (2026-10-21 on)
        "build_mr_terrain_routes.py",       # route runtime, dash/vehicle/icon scenes, the grids
        "campaign_route_paths.py",          # reads the installed map's pathfinding grid
        "_resource_terrain_routes_harness.lua",    # the routes' test, run by gen_mr_ui --selftest
        "test_service_labels.py",           # gen_mr_ui --selftest imports it
        "rpfm_client.py", "rpfm_mcp_bridge.py",                   # build_mr_terrain_routes --probe-pack's RPFM client
        "gen_ro_translation.py",            # the translation kit below (2026-11-11)
    )] + _translation(root) + ["Modding Files/reference/resource_overhaul_building_audit.md",
          "Modding Files/source/resource_overhaul/terrain_routes.lua",
          "Modding Files/source/resource_overhaul/trade_vehicles.json",
          "Modding Files/source/resource_overhaul/trade_vehicle_manifest.json",
          "Modding Files/source/resource_overhaul/cart_scene_builder/Program.cs",
          "Modding Files/source/resource_overhaul/cart_scene_builder/cart_scene_builder.csproj",
          "docs/RESOURCE_OVERHAUL_MECHANICS.md",
          "Modding Files/pack/script/campaign/mod/derpy_more_resources_ai.lua",
          "Modding Files/source/resource_overhaul/stores_panel.lua",
          "Modding Files/source/resource_overhaul/flows.lua",
          "Modding Files/pack/script/campaign/mod/derpy_more_resources_flows.lua",
          "Modding Files/pack/script/mct/settings/derpy_more_resources.lua",
          "Modding Files/pack/script/campaign/mod/derpy_more_resources_stores.lua",
          "Modding Files/pack/script/campaign/mod/derpy_hub_mr.lua",
          "Modding Files/source/derpy_hub/derpy_hud_hub.lua"]
    out = [(p, p) for p in same]
    out += [("docs/TRADE_RESOURCES.md", "docs/TRADE_RESOURCES.md"),
            ("docs/sessions/HANDOFF_20261001_COMMODITY_ICONS_AND_RESOURCE_MAP.md",
             "docs/history/HANDOFF_20261001_COMMODITY_ICONS_AND_RESOURCE_MAP.md")]
    return out


def refused(m):
    """Every manifest entry that must never be published, with why."""
    bad = []
    for src, _dst in m:
        low = src.lower()
        if low.endswith(REFUSED_EXT):
            bad.append((src, "art, CA ui file or game binary"))
        elif low.endswith(".tsv") and os.path.basename(src).split("__")[0] in CA_CLONES:
            bad.append((src, "CA's rows cloned out of db.pack"))
        elif os.path.basename(src) in CA_CLONE_FILES:
            bad.append((src, "CA's rows cloned out of db.pack"))
        elif src in REFUSED_FILES:
            bad.append((src, "embeds CA's campaign map grids"))
    return bad


def _selftest():
    m = manifest()
    assert not refused(m), refused(m)
    assert any(s.endswith("building_effects_junction_tables__derpy_more_resources.tsv") for s, _ in m), \
        "our own production rows are missing from the manifest"
    assert not any("building_levels_tables" in s for s, _ in m), "a CA clone got in"
    for probe in ("ui/campaign ui/city_info_bar.twui.xml", "x/resource_derpy_amber.png",
                  _SRC + "resources_tables__derpy_more_resources.tsv",
                  _SRC + "building_effects_junction_tables__derpy_more_resources_ca.tsv",
                  _SRC + "pooled_resources_tables__derpy_more_resources.tsv",
                  _SRC + "route_vehicle_land_chd_0.csc", REFUSED_FILES[0]):
        assert refused([(probe, probe)]), "refused() let %s through" % probe
    assert any(s.endswith("terrain_routes.lua") and "/source/" in s for s, _ in m), \
        "the route source is missing from the manifest"
    print("selftest ok: %d files, nothing refused" % len(m))


if __name__ == "__main__":
    m = manifest()
    bad = refused(m)
    if bad:
        for s, why in bad:
            print("REFUSED  %s  (%s)" % (s, why))
        sys.exit(1)
    if "--selftest" in sys.argv:
        _selftest()
    elif "--check" in sys.argv:
        found = SG.drift(ROOT, REPO, m)
        for s, _d, why in found:
            print("%-22s %s" % (why, os.path.relpath(s, ROOT)))
        print("%d file(s) drift" % len(found))
        sys.exit(1 if found else 0)
    else:
        found = SG.sync(ROOT, REPO, m)
        for s, _d, why in found:
            print("%-22s %s" % (why, os.path.relpath(s, ROOT)))
        print("synced %d file(s) into %s" % (len(found), REPO))

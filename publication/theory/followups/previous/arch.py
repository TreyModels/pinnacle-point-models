"""Exact minimum-bottleneck (b*) analysis of published Paleolithic directed operational chains."""
from __future__ import annotations
import csv
import heapq
import random
import statistics as st
from pathlib import Path

OUT = Path(__file__).resolve().parent

# Indivisible operational phases (cognigram sub-goals) from published Paleolithic chains.
PHASES = [
    "lithic_selection",              # 0: raw stone procurement
    "freehand_percussion",           # 1: Oldowan flake detachment
    "fire_control",                  # 2: controlled hearth maintenance
    "ochre_grinding",                # 3: iron-oxide pigment powder preparation
    "beeswax_fat_collection",        # 4: plasticizer / binder procurement
    "plant_gum_collection",          # 5: acacia gum harvesting
    "thermal_mixing_curing",         # 6: multi-variable fire-cured compound adhesive (Wadley 2009/2010)
    "wood_selection",                # 7: straight-grain wood procurement
    "debarking_scraping",            # 8: lithic scraping & shaping of wood
    "point_shaping_balancing",       # 9: Schöningen spear tip & aerodynamic balance (Haidle 2010)
    "shaft_straightening",           # 10: arrow/spear shaft straightening & calibration
    "fibre_harvesting",              # 11: inner-bark / sinew fibre extraction
    "cord_twisting",                 # 12: 3-ply twisted cordage (Hardy et al. 2020)
    "thermal_sand_bath_annealing",   # 13: buried sand-bath silcrete heat treatment (Brown et al. 2009/2012)
    "prepared_core_bladelet_flaking",# 14: prepared-core / microlithic bladelet detachment
    "backing_retouch",               # 15: microlith backing retouch
    "bifacial_or_prepared_point",    # 16: MSA stone point shaping
    "stave_tillering_nocking",       # 17: bow stave shaping, tillering & nocking (Lombard & Haidle 2012)
    "string_looping",                # 18: bowstring loop tying & tensioning
    "arrow_nocking",                 # 19: arrow shaft nocking & fletching prep
    "hafting_assembly",              # 20: composite hafting with adhesive + binding
    "bow_arrow_calibration",         # 21: symbiotic bow-and-arrow system integration (Lombard & Haidle 2012)
]
PHASE_IDX = {name: i for i, name in enumerate(PHASES)}

# Indivisible multi-variable thermal/chemical/mechanical phases given weight 2 in cognigram_weighted sensitivity.
COMPLEX_PHASES = {
    "thermal_sand_bath_annealing",
    "thermal_mixing_curing",
    "stave_tillering_nocking",
    "prepared_core_bladelet_flaking",
    "cord_twisting",
    "bow_arrow_calibration",
}

# Published target technologies: (id, label, age_ka, citation, required_phases, assembly_extra)
TARGETS = [
    (
        "oldowan_flake",
        "Oldowan flake",
        2600,
        "Haidle 2010; Paige & Perreault 2024",
        ["lithic_selection", "freehand_percussion"],
        0,
    ),
    (
        "schoningen_spear",
        "Schoningen wooden spear",
        300,
        "Haidle 2010",
        ["lithic_selection", "freehand_percussion", "wood_selection", "debarking_scraping", "point_shaping_balancing"],
        0,
    ),
    (
        "pp_silcrete_microlith",
        "PP5-6 heat-treated microlith",
        71,
        "Brown et al. 2009, 2012",
        ["lithic_selection", "fire_control", "thermal_sand_bath_annealing", "prepared_core_bladelet_flaking", "backing_retouch"],
        0,
    ),
    (
        "sibudu_adhesive",
        "Sibudu compound adhesive",
        70,
        "Wadley et al. 2009; Wadley 2010",
        ["fire_control", "ochre_grinding", "beeswax_fat_collection", "plant_gum_collection", "thermal_mixing_curing"],
        0,
    ),
    (
        "msa_hafted_spear",
        "MSA hafted stone-tipped spear",
        70,
        "Lombard 2005; Wadley et al. 2009; Haidle 2010",
        [
            "lithic_selection", "freehand_percussion", "bifacial_or_prepared_point",
            "wood_selection", "debarking_scraping", "shaft_straightening",
            "fire_control", "ochre_grinding", "beeswax_fat_collection", "plant_gum_collection", "thermal_mixing_curing",
            "fibre_harvesting", "cord_twisting",
            "hafting_assembly",
        ],
        0,
    ),
    (
        "msa_bow_arrow",
        "MSA bow-and-arrow set",
        64,
        "Lombard & Haidle 2012",
        [
            "lithic_selection", "fire_control", "thermal_sand_bath_annealing", "prepared_core_bladelet_flaking", "backing_retouch",
            "ochre_grinding", "beeswax_fat_collection", "plant_gum_collection", "thermal_mixing_curing",
            "wood_selection", "debarking_scraping", "stave_tillering_nocking", "shaft_straightening", "arrow_nocking",
            "fibre_harvesting", "cord_twisting", "string_looping",
            "hafting_assembly", "bow_arrow_calibration",
        ],
        0,
    ),
]

# Documented intermediate stepping-stone crafts: (id, category, required_phases)
STEPPING_STONES = [
    ("craft_flake", "lithic_fire", ["lithic_selection", "freehand_percussion"]),
    ("craft_fire", "lithic_fire", ["fire_control"]),
    ("craft_silcrete_bladelet", "lithic_fire", [
        "lithic_selection", "fire_control", "thermal_sand_bath_annealing",
        "prepared_core_bladelet_flaking", "backing_retouch"
    ]),
    ("craft_stone_point", "lithic_fire", ["lithic_selection", "freehand_percussion", "bifacial_or_prepared_point"]),
    ("craft_ochre_kit", "organic", ["ochre_grinding", "beeswax_fat_collection"]),
    ("craft_wooden_spear", "organic", [
        "lithic_selection", "freehand_percussion", "wood_selection",
        "debarking_scraping", "point_shaping_balancing"
    ]),
    ("craft_shaft", "organic", [
        "lithic_selection", "freehand_percussion", "wood_selection",
        "debarking_scraping", "shaft_straightening"
    ]),
    ("craft_cordage", "organic", ["fibre_harvesting", "cord_twisting"]),
    ("craft_bow_unstrung", "organic", [
        "lithic_selection", "freehand_percussion", "wood_selection",
        "debarking_scraping", "stave_tillering_nocking"
    ]),
    ("craft_bowstring", "organic", ["fibre_harvesting", "cord_twisting", "string_looping"]),
    ("craft_arrow_shaft", "organic", [
        "lithic_selection", "freehand_percussion", "wood_selection",
        "debarking_scraping", "shaft_straightening", "arrow_nocking"
    ]),
    ("craft_adhesive", "organic", [
        "fire_control", "ochre_grinding", "beeswax_fat_collection",
        "plant_gum_collection", "thermal_mixing_curing"
    ]),
    ("craft_hafted_arrow", "organic", [
        "lithic_selection", "fire_control", "thermal_sand_bath_annealing",
        "prepared_core_bladelet_flaking", "backing_retouch",
        "ochre_grinding", "beeswax_fat_collection", "plant_gum_collection", "thermal_mixing_curing",
        "wood_selection", "debarking_scraping", "shaft_straightening", "arrow_nocking",
        "fibre_harvesting", "cord_twisting", "hafting_assembly"
    ]),
]


def to_mask(phase_names):
    m = 0
    for name in phase_names:
        m |= 1 << PHASE_IDX[name]
    return m


def missing_weight(held_mask, req_mask, weights):
    missing = req_mask & ~held_mask
    total = 0
    for i, w in enumerate(weights):
        if missing & (1 << i):
            total += w
    return total


def bottleneck_monotone(target_mask, pool_masks, weights, start_mask=0):
    """Exact minimum-bottleneck barrier via monotone fixed-point binary search."""
    lo, hi = 0, missing_weight(start_mask, target_mask, weights)
    while lo < hi:
        mid = (lo + hi) // 2
        known = start_mask
        while True:
            prev = known
            for pm in pool_masks:
                if missing_weight(known, pm, weights) <= mid:
                    known |= pm
            if known == prev:
                break
        if missing_weight(known, target_mask, weights) <= mid:
            hi = mid
        else:
            lo = mid + 1
    return lo


def bottleneck_dijkstra(target_mask, pool_masks, weights, start_mask=0):
    """Independent exact shortest-max-jump solver over reachable mastery states."""
    items = list(pool_masks) + [target_mask]
    pq = [(0, start_mask)]
    best = {start_mask: 0}
    while pq:
        b, state = heapq.heappop(pq)
        if b > best.get(state, 10**9):
            continue
        if (state & target_mask) == target_mask:
            return b
        for pm in items:
            if (state & pm) == pm:
                continue
            jump = missing_weight(state, pm, weights)
            nb = max(b, jump)
            nstate = state | pm
            if nb < best.get(nstate, 10**9):
                best[nstate] = nb
                heapq.heappush(pq, (nb, nstate))
    raise RuntimeError("target unreachable")


def get_pool(regime):
    if regime == "disjoint":
        return []
    if regime == "lithic_fire_only":
        return [to_mask(ph) for _, cat, ph in STEPPING_STONES if cat == "lithic_fire"]
    if regime == "full_hidalgo":
        return [to_mask(ph) for _, _, ph in STEPPING_STONES]
    raise ValueError(regime)


def quant(vals, q):
    s = sorted(vals)
    k = (len(s) - 1) * q
    lo = int(k)
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (k - lo) * (s[hi] - s[lo])



import itertools
t=to_mask(TARGETS[-1][4])
with open('repertoire.csv','w') as f:
 w=csv.writer(f);w.writerow(['included_organic','barrier'])
 org=[x for x,c,p in STEPPING_STONES if c=='organic']
 for i in range(len(org)+1):
  for subset in itertools.combinations(org,i):
   pool=[to_mask(p) for x,c,p in STEPPING_STONES if c!='organic' or x in subset]
   w.writerow([' '.join(subset),bottleneck_monotone(t,pool,[1]*len(PHASES))])

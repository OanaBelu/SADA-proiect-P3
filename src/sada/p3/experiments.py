"""O rulare a experimentului principal, apelată de scripts/run_all.py. TODO (GHID.md, pasul 8).

Schița:
    cfg = scenario["_cfg"]
    G = load_graph(cfg["data"]["graph"]); pairs = load_pairs(cfg["data"]["od_pairs"])
    base = od_costs(G, pairs)
    edges_to_fail = ... după scenario["failure"] (random / targeted / group)
    rec = HierarchicalRecovery(...) după variant["levels"] (none / level2 / all)
    pas cu pas: elimină muchiile (toate deodată sau progresiv), rec.step(network, t)
    return {"od_connected_pct": ..., "cost_increase_pct": ...,
            "backup_routes_used": ..., "recovery_steps": ...}
"""
from __future__ import annotations

import json

import networkx as nx
import numpy as np
import pandas as pd

from . import failures, routes
from .graph_io import load_graph
from .metrics import connectivity_report, od_costs
from .od import load_pairs
from .recovery import HierarchicalRecovery, NetworkState


def lungimi(network):
    # cat de lung e drumul de acum al fiecarei calatorii, in metri (inf = fara drum)
    out = []
    # harta fara strazile inchise, facuta o singura data
    harta = network.view()
    for od, _ in network.od_keys():
        drum = network.current[od]
        if network.route_ok(drum):
            out.append(nx.path_weight(harta, drum, "length"))
        else:
            out.append(np.inf)
    return np.array(out)


def run_one(scenario: dict, variant: dict, rng, seed: int) -> dict:
    # iau setarile din config, puse de run_all in scenariu
    cfg = scenario["_cfg"]
    # incarc harta si calatoriile, ca in demo_prototip.py
    G = load_graph(cfg["data"]["graph"])
    pairs = load_pairs(cfg["data"]["od_pairs"])
    # pregatesc drumul a si drumul b pentru fiecare calatorie (routes.py)
    R = routes.precompute(G, pairs, weight=cfg["od"]["weight"])
    # fac tabla: la inceput fiecare calatorie merge pe drumul a
    network = NetworkState(G, pairs, R)
    # cat de lungi sunt drumurile inainte de dezastru
    cost_inainte = lungimi(network)
    # aleg strazile care se inchid, dupa tipul dezastrului
    if scenario["failure"] == "random":
        de_inchis = failures.random_failures(G, cfg["failures"]["max_frac"], rng)
    elif scenario["failure"] == "group":
        toate = json.load(open(cfg["data"]["group_scenarios"], encoding="utf-8"))
        de_inchis = failures.group_failure(G, toate[scenario["group"]])
    elif scenario["failure"] == "targeted":
        # citesc importanta fiecarei strazi din fisier
        tabel = pd.read_csv(cfg["data"]["importance"])
        # o pun intr-un dictionar: (u, v, cheie) -> importanta
        importanta = {(r.u, r.v, r.key): r.importance for r in tabel.itertuples()}
        de_inchis = failures.targeted_failures(G, cfg["failures"]["max_frac"], importanta)
    # aleg dispecerul dupa varianta: none = fara, level2 = fara nivelul 3, all = toate
    if variant["levels"] == "none":
        rec = None
    else:
        rec = HierarchicalRecovery({"nivel3": variant["levels"] == "all"})
    # inchid strazile in trepte, iar dupa fiecare treapta dispecerul face o tura
    trepte = 1 if scenario["failure"] == "group" else cfg["failures"]["steps"]
    for t, strazi in enumerate(np.array_split(de_inchis, trepte), start=1):
        network.fail(strazi)
        if rec is not None:
            rec.step(network, t)
    # compar drumurile de acum cu cele dinainte de dezastru
    prioritare = [prio for _, prio in network.od_keys()]
    rezultat = connectivity_report(lungimi(network), cost_inainte, prioritare)
    # cate calatorii merg pe drumul b si in cate ture a intervenit dispecerul
    rezultat["backup_routes_used"] = list(network.level.values()).count(2)
    rezultat["recovery_steps"] = len(rec.k.history) if rec is not None else 0
    # cate calatorii mai au vreun drum pe harta ramasa, indiferent de dispecer
    ramasa = G.copy()
    ramasa.remove_edges_from(network.failed)
    rezultat["path_exists_pct"] = 100 * np.isfinite(od_costs(ramasa, pairs)).mean()
    return rezultat

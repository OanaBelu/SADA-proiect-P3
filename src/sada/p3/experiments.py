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

from . import routes
from .graph_io import load_graph
from .od import load_pairs
from .recovery import NetworkState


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

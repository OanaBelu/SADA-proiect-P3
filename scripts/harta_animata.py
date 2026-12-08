"""Harta animata pentru demo: inundatia pe Bega, cu dispecerul nostru -> vizualizare/pagina/sim.js."""
import json

from sada.config import load_config
from sada.p3 import failures, routes
from sada.p3.graph_io import load_graph
from sada.p3.od import load_pairs
from sada.p3.recovery import HierarchicalRecovery, NetworkState

# incarc harta, calatoriile si drumurile a si b, ca in run_one
cfg = load_config("config/default.yaml")
G = load_graph(cfg["data"]["graph"])
pairs = load_pairs(cfg["data"]["od_pairs"])
R = routes.precompute(G, pairs, weight=cfg["od"]["weight"])
network = NetworkState(G, pairs, R)
calatorii = network.od_keys()

# CULORI: violet = drumul b, roz = drum nou spre spital (ca, crucea spitalelor)  
VIOLET, ROZ = "#b48cff", "#ff7aa8"


def puncte(drum, plecare, oprire=None):
    """transform un drum (lista de noduri) in puncte [secunda, nod] pentru harta."""
    t = plecare
    out = [[round(t, 1), str(drum[0])]]
    for u, v in zip(drum, drum[1:]):
        # daca strada din fata e inchisa, masina ramane aici
        if oprire and (u, v) in oprire:
            break
        t += min(d["travel_time"] for d in G[u][v].values())
        out.append([round(t, 1), str(v)])
    return out


# valul 1: in primele 20 de minute toate calatoriile merg pe drumul a
vehicule = []
for i, (od, spre_spital) in enumerate(calatorii):
    plecare = (i * 7) % 1100
    vehicule.append({"id": f"a{i}", "puncte": puncte(network.current[od], plecare)})
# minutul 20: inundatia inchide strazile, iar dispecerul face o tura
toate = json.load(open(cfg["data"]["group_scenarios"], encoding="utf-8"))
de_inchis = failures.group_failure(G, toate["coridor_inundatie"])
network.fail(de_inchis)
rec = HierarchicalRecovery({})
rec.step(network, 1)
inchise = {(u, v) for u, v, k in network.failed}

# valul 2: aceleasi calatorii pleaca pe drumul ales de dispecer
fara_drum = 0
for i, (od, spre_spital) in enumerate(calatorii):
    plecare = 1300 + (i * 7) % 1100
    drum = network.current[od]
    if network.route_ok(drum):
        masina = {"id": f"b{i}", "puncte": puncte(drum, plecare)}
        if network.level[od] == 2:
            masina["culoare"] = VIOLET
        elif network.level[od] == 3:
            masina["culoare"] = ROZ
    else:
        # fara drum: merge pe drumul a pana la prima strada inchisa si ramane blocata
        fara_drum += 1
        masina = {"id": f"b{i}", "puncte": puncte(R[od]["primary"], plecare, inchise), "stare": "blocat"}
    vehicule.append(masina)

# evenimentele din jurnalul paginii
evenimente = [
    {"t_s": 1200, "text": f"inundatia pe Bega: {len(de_inchis)} strazi inchise",
    "inchise": [[str(u), str(v)] for u, v in inchise]},
    {"t_s": 1210, "text": f"dispecerul: {list(network.level.values()).count(2)} calatorii pe drumul b, "
                        f"{list(network.level.values()).count(3)} la nivelul 3, din care {fara_drum} fara drum"},
]
durata = max(m["puncte"][-1][0] for m in vehicule) + 60
film = {"descriere": "P3: inundatia pe Bega, cu dispecerul MAPE-K", "durata_s": durata,
        "vehicule": vehicule, "evenimente": evenimente}
with open("vizualizare/pagina/sim.js", "w", encoding="utf-8") as f:
    f.write("window.SIM = " + json.dumps(film, ensure_ascii=False) + ";")
print(f"scris vizualizare/pagina/sim.js: {len(vehicule)} masini, {fara_drum} blocate")
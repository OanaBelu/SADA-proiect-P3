# P3. Toleranță ierarhică la defectare pe rețeaua rutieră a Timișoarei

Proiect la **Sisteme autoadaptive. Design și aplicații**.

Pe harta centrului Timișoarei se închid străzi (aleator, țintit sau în grup: inundație, poduri, axa centrală). Un dispecer MAPE-K (`src/sada/p3/recovery.py`) recuperează călătoriile pe trei niveluri:

1. **detecție**: găsește călătoriile care trec pe străzile închise;
2. **corecție**: le mută pe drumul de rezervă B, calculat dinainte;
3. **degradare controlată**: dacă și drumul B e blocat, caută un drum nou pe harta rămasă, doar pentru călătoriile spre spitale.

Separat, o buclă Langton care se autoreplică, comparată cu refacerea unei rute.

## Instalare

```powershell
powershell -ExecutionPolicy Bypass -File setup\setup.ps1
.\.venv\Scripts\Activate.ps1
```

## Comenzi

```powershell
python scripts\inspect_graph.py data\p3_retea\retea.graphml   # verifică graful, desen în results/figures/network.pdf
python scripts\prepare_od.py                                  # perechile OD -> data/od_pairs.csv
python scripts\harta_spitale.py                               # harta cu spitalele -> results/figures/harta_spitale.pdf / .png
pytest -q                                                     # toate testele
```

Demo-ul, experimentele și graficele:

```powershell
python scripts\demo_prototip.py --group coridor_inundatie      # demo pe inundație, jurnal în results/logs/demo_p3.jsonl
python scripts\run_all.py                                       # cele 300 de rulări -> results/results.csv (~40 min)
python scripts\run_all.py --set experiment.n_runs=3             # test rapid, 3 seed-uri
python scripts\make_figures.py                                  # graficele -> results/figures/, tabelele -> results/tables/
```

Defectele (`failures.py`), câte unul:

```powershell
pytest -v -k random                                           # random_failures: străzi alese la întâmplare
pytest -v -k targeted                                         # targeted_failures: cele mai importante străzi
```

## Experimentele

O rulare = un scenariu de defect + o variantă a dispecerului + un seed (`run_one` din `src/sada/p3/experiments.py`). Străzile se închid în 10 trepte, până la 10 % din rețea (grupurile se închid dintr-odată), iar dispecerul face o tură după fiecare treaptă.

- 5 scenarii: `aleator`, `tintit`, `inundatie`, `rauri` (podurile), `central` (axa centrală);
- 3 variante: `fara_recuperare` (referința), `doar_nivel2` (doar drumul B), `nivele_1_3` (dispecerul complet);
- 20 de seed-uri (3000-3019).

5 × 3 × 20 = 300 de rulări. Seed-ul schimbă rezultatul doar la `aleator`; celelalte scenarii închid mereu aceleași străzi. Măsurile notate pentru fiecare rulare: câte călătorii au drum (`od_connected_pct`), câte spre spitale (`priority_connected_pct`), câte mai au vreun drum pe hartă (`path_exists_pct`), cu cât s-au lungit drumurile (`cost_increase_pct`), câte merg pe drumul B (`backup_routes_used`) și câte ture a făcut dispecerul (`recovery_steps`).

## Date

Rețeaua: 1141 de intersecții și 2865 de străzi, din OpenStreetMap. Călătoriile (perechile OD): 300 eșantionate după populație + 36 spre spitale, seed 42. Sursele și licențele sunt în `data/DATA.md`.

## Pornit din

Kitul de pornire P3 și resursele cursului.

## Ce am adăugat

- datele din resursele cursului, instalate cu `instaleaza.py` (`data/p3_retea/`, `data/ca/`);
- perechile OD generate cu `scripts/prepare_od.py` și fixate (`data/od_pairs.csv`);
- harta cu spitalele: `scripts/harta_spitale.py` → `results/figures/harta_spitale.pdf` / `.png`;
- rutele principale și de rezervă, fără străzi comune, în niciun sens: `src/sada/p3/routes.py` (`backup_route`, `precompute`);
- defectele aleatoare, țintite și în grup: `src/sada/p3/failures.py` (`random_failures`, `targeted_failures`, `group_failure`);
- dispecerul MAPE-K pe trei niveluri: `src/sada/p3/recovery.py` (`monitor`, `analyze`, `plan`, `execute`);
- o rulare de experiment: `src/sada/p3/experiments.py` (`run_one`);
- în `config/default.yaml`: scenariile, variantele și măsurile desenate în grafice;
- planul de implementare: `docs/P3_Implementare.pdf`.

"""Comparatiile pe perechi de seed-uri (Wilcoxon + Holm) pentru toate scenariile."""

import pandas as pd

from sada.statistica_pereche import paired_table, to_markdown

# citesc cele 300 de rulari
df = pd.read_csv("results/results.csv")
# compar fiecare varianta cu referinta, seed cu seed
tabel = paired_table(      
    df,
    scenarios=["aleator", "tintit", "inundatie", "rauri", "central"],
    comparisons=[("doar_nivel2", "fara_recuperare"), ("nivele_1_3", "fara_recuperare")],
    metrics=["od_connected_pct", "priority_connected_pct"],
)
# salvez tabelul: csv pentru mine, markdown pentru raport
tabel.to_csv("results/tables/comparisons_paired.csv", index=False)
text = to_markdown(tabel)
with open("results/tables/comparisons_paired.md", "w", encoding="utf-8") as f:
    f.write(text)
print(text)
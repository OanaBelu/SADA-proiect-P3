"""Bucla Langton: numarul de bucle la fiecare pas si perioada de copiere."""
import matplotlib.pyplot as plt

from sada.p3.ca import RuleTable, TableCA, read_rle
from sada.p3.verificare_golly import CopyTracker

# desenez numarul de bucle in timp
from sada.plotting import savefig, setup_style

# citesc regula si bucla de start
regula = RuleTable.from_file("data/ca/Langtons-Loops.rule")
ca = TableCA(regula)
bucla = read_rle("data/ca/Langtons-Loops.rle")
# pun bucla in mijlocul unei table de 200 x 200, ca sa nu atinga marginea
tabla = ca.place(bucla, shape=(200, 200))
# numaratorul de bucle; il pornesc cu bucla de start
numarator = CopyTracker(bucla)
numarator.update(tabla)
# rulez 1200 de pasi si notez la fiecare pas cate bucle am vazut pana atunci  
pasi = 1200
numar_bucle = []
prima_copie = None
for t in range(1, pasi + 1):
    tabla = ca.step(tabla)
    numarator.update(tabla)
    numar_bucle.append(numarator.count)
    # tin minte primul pas la care apare a doua bucla
    if prima_copie is None and numarator.count >= 2:
        prima_copie = t
print(f"perioada de copiere: {prima_copie} pasi")
print(f"bucle dupa {pasi} de pasi: {numarator.count}")

setup_style()
fig, ax = plt.subplots(figsize=(6, 3.4))
ax.plot(range(1, pasi + 1), numar_bucle)
ax.axvline(prima_copie, color="gray", linestyle="--", label=f"prima copie: pasul {prima_copie}")
ax.set_xlabel("Pas")
ax.set_ylabel("Bucle")
ax.set_title("Bucla Langton: numărul de bucle în timp")
ax.legend()
savefig(fig, "results/figures/ca_numar_bucle")
print("salvat results/figures/ca_numar_bucle.png")
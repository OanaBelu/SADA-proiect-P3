"""Bucla Langton: sterg o celula la un anumit pas si numar buclele dupa."""
from sada.p3.ca import RuleTable, TableCA, read_rle
from sada.p3.verificare_golly import CopyTracker

ca = TableCA(RuleTable.from_file("data/ca/Langtons-Loops.rule"))
bucla = read_rle("data/ca/Langtons-Loops.rle")
# coltul din stanga sus al buclei pe tabla de 200 x 200 (ca.place o pune la mijloc)
R0, C0 = 95, 92

def ruleaza(pas_defect=None, celula=None, pasi=450):
    """rulez bucla; la pas_defect sterg celula (rand, coloana din bucla de start)."""
    tabla = ca.place(bucla, shape=(200, 200))
    numarator = CopyTracker(bucla)
    numarator.update(tabla)
    valoare_veche = None
    for t in range(1, pasi + 1):
        if t == pas_defect:
            r, c = R0 + celula[0], C0 + celula[1]
            valoare_veche = int(tabla[r, c])
            tabla[r, c] = 0
        tabla = ca.step(tabla)
        numarator.update(tabla)
    return numarator.count, valoare_veche

# locurile pe bucla de start: (rand, coloana)
locuri = {
    "genom": (1, 2),
    "perete interior": (2, 3),
    "perete exterior": (0, 4),
    "brat": (8, 11),
}
momente = [1, 75, 140]

referinta, _ = ruleaza()
print(f"fara defect: {referinta} bucle la pasul 450")
for pas in momente:
    for nume, celula in locuri.items():
        bucle, vechi = ruleaza(pas, celula)
        if vechi == 0:
            efect = "celula era deja goala, nicio schimbare"
        elif bucle == referinta:
            efect = "fara efect"
        elif bucle == 1:
            efect = "copierea s-a oprit"
        else:
            efect = "mai putine bucle"
        print(f"pasul {pas:3d}, {nume:15s}: {bucle} bucle ({efect})")
import csv, os, shutil, sys
from shapely import wkt

csv.field_size_limit(10**8)
communes = {}
with open("data/communes.csv", encoding="utf-8", newline="") as f:
    for r in csv.DictReader(f):
        pt = wkt.loads(r["wkt"]).representative_point()   # point garanti dans la commune
        communes[(r["province"], r["nom"])] = (pt.x, pt.y)

with open("data/etablissements_officiels.csv", encoding="utf-8", newline="") as f:
    etabs = list(csv.DictReader(f))
manquants = {(e["province"], e["commune"]) for e in etabs} - set(communes)
if manquants:
    sys.exit(f"Communes introuvables, rien n'a été modifié : {manquants}")

if os.path.exists("data/etablissements.csv") and not os.path.exists("data/etablissements_osm.csv"):
    shutil.copy("data/etablissements.csv", "data/etablissements_osm.csv")
with open("data/etablissements.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["etab_id", "nom", "type", "lon", "lat"])
    for e in etabs:
        w.writerow([e["etab_id"], e["nom"], e["type"], *communes[(e["province"], e["commune"])]])
print(len(etabs), "établissements placés dans",
      len({(e["province"], e["commune"]) for e in etabs}), "communes")

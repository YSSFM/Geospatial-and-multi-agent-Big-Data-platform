import csv, glob, os, re, unicodedata
import geopandas as gpd #type:ignore

gpkg = glob.glob("data/geofabrik/**/*.gpkg", recursive=True)[0]
g = gpd.read_file(gpkg, layer="gis_osm_adminareas_a_free",
                  bbox=(-6.1, 32.6, -2.9, 35.0), engine="pyogrio")

def francais(t):
    # garde l'écriture latine (retire arabe et tifinagh)
    t = "".join(c for c in str(t) if ord(c) < 0x250 or c == "\u2019")
    return " ".join(t.split())

def cle(t):
    t = unicodedata.normalize("NFD", t).encode("ascii", "ignore").decode()
    return "".join(c for c in t.lower() if c.isalnum())

g["nom"] = g["name"].map(francais)
region = g[(g.fclass == "admin_level4") & g.nom.str.startswith("Fès-Meknès")].geometry.iloc[0]

prov = g[g.fclass == "admin_level5"]
prov = prov[prov.representative_point().within(region)].copy()
prov["province"] = prov.nom.str.replace(
    r"^(Province|Pr[ée]fecture)\s+(de\s+|d['’]\s*)", "", regex=True, flags=re.I)
print(len(prov), "provinces :", sorted(prov.province))

com = g[g.fclass == "admin_level8"]
communes = []
for _, c in com.iterrows():
    pt = c.geometry.representative_point()
    for _, p in prov.iterrows():
        if pt.within(p.geometry):
            communes.append((p.province, c.nom, c.geometry.wkt))
            break
communes.sort(key=lambda x: (x[0], x[1]))
print(len(communes), "communes")
for p in sorted(prov.province):
    print(" ", p, ":", sum(x[0] == p for x in communes))

if not os.path.exists("data/population.csv"):
    with open("data/population_modele.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["province", "nom", "population"])
        w.writerows([x[0], x[1], ""] for x in communes)
    print("Remplissez data/population_modele.csv puis enregistrez-le sous data/population.csv")
    raise SystemExit

with open("data/population.csv", encoding="utf-8-sig", newline="") as f:
    sep = ";" if ";" in f.readline() else ","
    f.seek(0)
    pop = {}
    for r in csv.DictReader(f, delimiter=sep):
        n = re.sub(r"\D", "", r["population"] or "")
        if n:
            pop[(cle(r["province"]), cle(r["nom"]))] = int(n)

manquantes = []
with open("data/communes.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["commune_id", "nom", "province", "population", "wkt"])
    for i, (province, nom, wkt) in enumerate(communes, 1):
        k = (cle(province), cle(nom))
        if k in pop:
            w.writerow([f"COMMUNE_{i:03d}", nom, province, pop[k], wkt])
        else:
            manquantes.append((province, nom))
print("Avec population :", len(communes) - len(manquantes), "/", len(communes))
for m in manquantes:
    print("SANS POPULATION :", *m)
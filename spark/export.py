import csv, json, os
from decimal import Decimal
from commun import session

DOSSIER = "export"  # créé dans /root/projet (lancer.sh s'y place)
TABLES = [
    "gold.indicateurs",
    "gold.activite_par_commune",
    "silver.communes",
    "silver.health_facilities",
    "silver.roads",
    "silver.healthcare_activity",
]
NOTE = """Données pour les rôles 3 et 4 - Inégalités d'accès aux soins en Fès-Meknès

Limites à respecter :
- distance_km : les établissements sont placés dans leur commune faute de coordonnées ;
  ne pas l'interpréter sans réserve.
- Un hôpital compte autant qu'un dispensaire ; le privé n'est pas inclus.
- Exclus : LSP, CRSR, CDTMR, CRO, CPU.
- La commune de Fès est représentée par un seul point ; distances à vol d'oiseau.
- L'activité (flux) est SIMULÉE.
- La correspondance des noms de communes reste à relire.

Sources à citer : OpenStreetMap (ODbL), HCP (RGPH 2024), ministère de la Santé (listes 2025).
"""


def convertir(v):
    return float(v) if isinstance(v, Decimal) else str(v)


os.makedirs(DOSSIER, exist_ok=True)
s = session("export")

for table in TABLES:
    df = s.table("lake." + table)
    lignes = df.collect()  # petites tables : tient en mémoire
    nom = table.replace(".", "_")
    with open(f"{DOSSIER}/{nom}.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(df.columns)
        w.writerows(lignes)
    print(table, len(lignes))

    if table == "gold.indicateurs":  # carte prête à l'emploi
        features = []
        for ligne in lignes:
            d = ligne.asDict()
            feature = json.loads(d.pop("geojson"))
            feature["properties"].update(d)
            features.append(feature)
        with open(f"{DOSSIER}/indicateurs.geojson", "w", encoding="utf-8") as f:
            json.dump({"type": "FeatureCollection", "features": features}, f,
                      ensure_ascii=False, default=convertir)

with open(f"{DOSSIER}/LISEZMOI.txt", "w", encoding="utf-8") as f:
    f.write(NOTE)
s.stop()

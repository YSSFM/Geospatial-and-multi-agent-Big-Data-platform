import glob, zipfile
import geopandas as gpd #type:ignore
import pyogrio #type:ignore


BBOX = (-6.1, 32.6, -2.9, 35.0) # ouest, sud, est, nord : large, filtré ensuite
SANTE = ["hospital", "clinic", "doctors", "pharmacy"]
ROUTES = ["motorway", "trunk", "primary", "secondary", "tertiary"]

archive = glob.glob("data/*free.gpkg*.zip")[0]
with zipfile.ZipFile(archive) as z:
    nom = next(n for n in z.namelist() if n.endswith(".gpkg"))
    gpkg = z.extract(nom, "data/geofabrik")

couches = [c[0] for c in pyogrio.list_layers(gpkg)]
print("Couches disponibles :", couches)


def lire(couche):
    return gpd.read_file(gpkg, layer=couche, bbox=BBOX, engine="pyogrio")

lignes = []
for couche in ("gis_osm_pois_free", "gis_osm_pois_a_free"): # points et bâtiments
    g = lire(couche)
    g = g[g.fclass.isin(SANTE)]
    p = g.geometry.representative_point()
    for (_, r), pt in zip(g.iterrows(), p):
        lignes.append({"etab_id": f"{couche[8:-5]}-{r.osm_id}", "nom": r["name"],
                       "type": r.fclass, "lon": pt.x, "lat": pt.y})
        
etabs = gpd.pd.DataFrame(lignes)
etabs.to_csv("data/etablissements.csv", index=False)
print(etabs.type.value_counts())

r = lire("gis_osm_roads_free")
r = r[r.fclass.isin(ROUTES)]
gpd.pd.DataFrame({"route_id": r.osm_id, "wkt": r.geometry.to_wkt()}).to_csv("data/routes.csv", index=False)
print(len(etabs), "établissements,", len(r), "routes")
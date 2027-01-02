import glob
import geopandas as gpd

f = glob.glob("data/geofabrik/**/*.gpkg", recursive=True)[0]
g = gpd.read_file(f, layer="gis_osm_adminareas_a_free",
                  bbox=(-6.1, 32.6, -2.9, 35.0), engine="pyogrio")
print(g.columns.tolist())
print(g.fclass.value_counts())
for niveau, x in g.groupby("fclass"):
    print(niveau, len(x), x["name"].head(15).tolist())

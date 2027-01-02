from commun import session

s = session("silver")

def ecrire(q, table):
    s.sql(q).writeTo(f"lake.silver.{table}").using("iceberg").createOrReplace()
    print(table, s.table(f"lake.silver.{table}").count())

ecrire("""SELECT commune_id, trim(nom) nom, trim(province) province,
            CAST(population AS INT) population, wkt
            FROM lake.bronze.communes
            WHERE CAST(population AS INT) > 0 AND wkt IS NOT NULL""", "communes")

ecrire("""
 WITH e AS (
 SELECT etab_id, first(type) type, first(CAST(lon AS DOUBLE)) lon, first(CAST(lat AS DOUBLE)) lat
 FROM lake.bronze.health_facilities
 WHERE lon IS NOT NULL AND lat IS NOT NULL AND type <> 'pharmacy'
 GROUP BY etab_id)
 SELECT e.*, c.commune_id FROM e
 JOIN lake.silver.communes c
 ON ST_Contains(ST_GeomFromWKT(c.wkt), ST_Point(e.lon, e.lat))""", "health_facilities")

ecrire("""SELECT DISTINCT route_id, wkt FROM lake.bronze.roads
 WHERE wkt IS NOT NULL""", "roads")

s.stop()
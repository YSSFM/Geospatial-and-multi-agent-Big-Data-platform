from commun import session

RAYON_KM = 30
s = session("gold")
s.sql("""SELECT commune_id, nom, province, population, ST_GeomFromWKT(wkt) g
 FROM lake.silver.communes""").cache().createOrReplaceTempView("c")
s.sql("""SELECT etab_id, commune_id, ST_Point(lon, lat) p
 FROM lake.silver.health_facilities""").createOrReplaceTempView("e")
s.sql("""SELECT c.commune_id, c.population, e.etab_id,
 ST_DistanceSphere(ST_Centroid(c.g), e.p)/1000 km
 FROM c CROSS JOIN e""").cache().createOrReplaceTempView("d")
s.sql(f"""SELECT etab_id, 1.0/SUM(population) r FROM d
 WHERE km <= {RAYON_KM} GROUP BY etab_id""").createOrReplaceTempView("r")
s.sql(f"""SELECT d.commune_id, SUM(r.r)*10000 score FROM d JOIN r ON d.etab_id = r.etab_id
 WHERE d.km <= {RAYON_KM} GROUP BY d.commune_id""").createOrReplaceTempView("sc")
s.sql("""SELECT c.commune_id,
 SUM(ST_LengthSpheroid(ST_Intersection(c.g, ST_GeomFromWKT(t.wkt))))/1000 routes_km
 FROM c JOIN lake.silver.roads t ON ST_Intersects(c.g, ST_GeomFromWKT(t.wkt))
 GROUP BY c.commune_id""").createOrReplaceTempView("rt")

gold = s.sql("""
 WITH x AS (
 SELECT c.commune_id, c.nom, c.province, c.population,
 c.population/(ST_AreaSpheroid(c.g)/1e6) densite, m.distance_km,
 COALESCE(n.nb_etab, 0) nb_etab,
 COALESCE(n.nb_etab, 0)*10000.0/c.population etab_pour_10000,
 COALESCE(rt.routes_km, 0) routes_km, COALESCE(sc.score, 0) score, c.g
 FROM c
 LEFT JOIN (SELECT commune_id, MIN(km) distance_km FROM d GROUP BY commune_id) m
 ON c.commune_id = m.commune_id
 LEFT JOIN (SELECT commune_id, COUNT(*) nb_etab FROM e GROUP BY commune_id) n
 ON c.commune_id = n.commune_id
 LEFT JOIN sc ON c.commune_id = sc.commune_id
 LEFT JOIN rt ON c.commune_id = rt.commune_id),
 y AS (SELECT *, score <= percentile_approx(score, 0.25) OVER () alerte FROM x)
 SELECT commune_id, nom, province, population, densite, distance_km, nb_etab,
 etab_pour_10000, routes_km, score, alerte,
 concat('{"type":"Feature","properties":{"fillColor":',
 CASE WHEN alerte THEN '[220,50,50,180]' ELSE '[60,160,90,180]' END,
 '},"geometry":', ST_AsGeoJSON(g), '}') geojson
 FROM y""")

gold.writeTo("lake.gold.indicateurs").using("iceberg").createOrReplace()
gold.drop("geojson").orderBy("score").show(10)
s.stop()
from commun import session

s = session("verif")
for t in ("bronze.communes", "silver.communes", "bronze.health_facilities",
 "silver.health_facilities", "gold.indicateurs"):
 print(t, s.table("lake." + t).count())
s.sql("""SELECT COUNT(*) - COUNT(DISTINCT commune_id) doublons,
 SUM(CASE WHEN distance_km IS NULL OR score < 0 THEN 1 ELSE 0 END) anomalies
 FROM lake.gold.indicateurs""").show()
s.sql("""SELECT province, COUNT(*) communes, ROUND(AVG(distance_km),1) distance_km,
 ROUND(AVG(score),3) score FROM lake.gold.indicateurs GROUP BY province ORDER BY score""").show()
s.stop()
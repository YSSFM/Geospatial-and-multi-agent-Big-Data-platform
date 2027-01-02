from commun import session

s = session("verif_flux")
for t in ("bronze.healthcare_activity", "silver.healthcare_activity", "gold.activite_par_commune"):
    print(t, s.table("lake." + t).count())
s.sql("""SELECT COUNT(*) - COUNT(DISTINCT event_id) doublons,
  SUM(CASE WHEN data_origin <> 'SIMULATED' THEN 1 ELSE 0 END) non_simules
  FROM lake.silver.healthcare_activity""").show()
s.stop()

from commun import session

s = session("silver_activity")
s.sql("""SELECT DISTINCT event_id, to_timestamp(event_time) event_time, commune_id, facility_id,
 consultations, available_beds, waiting_time_minutes, data_origin
 FROM lake.bronze.healthcare_activity
 WHERE event_id IS NOT NULL AND data_origin = 'SIMULATED'
 AND consultations >= 0 AND available_beds >= 0 AND waiting_time_minutes >= 0
 """).writeTo("lake.silver.healthcare_activity").using("iceberg").createOrReplace()
s.sql("""SELECT commune_id, SUM(consultations) consultations, AVG(available_beds) lits_moyens,
 AVG(waiting_time_minutes) attente_moyenne, 'SIMULATED' data_origin
 FROM lake.silver.healthcare_activity GROUP BY commune_id
 """).writeTo("lake.gold.activite_par_commune").using("iceberg").createOrReplace()
s.stop()
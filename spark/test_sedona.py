from commun import session
s = session("test")
s.sql("SELECT ST_DistanceSphere(ST_Point(-5.00, 34.03), ST_Point(-5.55, 33.89))/1000 km").show()
s.stop()
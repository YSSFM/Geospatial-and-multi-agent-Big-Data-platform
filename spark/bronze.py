from commun import session

R = "hdfs://hadoop-master:9000/project/bronze/static"
s = session("bronze")

for table, chemin in [("communes", "boundaries/communes.csv"),
                      ("health_facilities", "health_facilities/etablissements.csv"),
                      ("roads", "roads/routes.csv")]:
    
    df = s.read.option("header", True).csv(f"{R}/{chemin}") # tout en texte : brut
    df.writeTo(f"lake.bronze.{table}").using("iceberg").createOrReplace()
    print(table, df.count())

s.stop()
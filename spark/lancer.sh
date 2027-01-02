#!/bin/bash
# Utilisation : bash lancer.sh traitement.py (le mot de passe est lu dans /root/projet/pg.env)
set -a; source /root/projet/pg.env; set +a
export PYSPARK_PYTHON=python3
P=org.apache.sedona:sedona-spark-shaded-3.5_2.12:1.7.2,org.datasyslab:geotools-wrapper:1.7.2-28.5
P=$P,org.apache.iceberg:iceberg-spark-runtime-3.5_2.12:1.6.1,org.postgresql:postgresql:42.7.4
P=$P,org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.1
cd /root/projet && /usr/local/spark/bin/spark-submit --master "local[2]" --driver-memory 2g --packages $P "$1"
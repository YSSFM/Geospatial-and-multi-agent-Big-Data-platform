import csv, json, random, time, uuid
from datetime import datetime, timezone
from kafka import KafkaProducer

csv.field_size_limit(10**8)
def lire(nom):
    with open(f"/root/projet/{nom}", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

ids = {(r["province"], r["nom"]): r["commune_id"] for r in lire("communes.csv")}
etabs = [(e["etab_id"], ids[(e["province"], e["commune"])])
         for e in lire("etablissements_officiels.csv")]

p = KafkaProducer(bootstrap_servers="kafka:9092", acks="all",
                  value_serializer=lambda v: json.dumps(v).encode())
N, debut = 600, time.time()
for _ in range(N):
    facility, commune = random.choice(etabs)
    p.send("healthcare-activity-events", {
        "event_id": str(uuid.uuid4()),
        "event_time": datetime.now(timezone.utc).isoformat(),
        "commune_id": commune, "facility_id": facility,
        "consultations": random.randint(0, 20),
        "available_beds": random.randint(0, 10),
        "waiting_time_minutes": random.randint(0, 180),
        "data_origin": "SIMULATED"}).get(timeout=30)
    time.sleep(0.1)
p.close()
print(f"{N} messages acquittés, {N / (time.time() - debut):.1f} messages/s")

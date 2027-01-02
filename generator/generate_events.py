import json, os, random, time, uuid
from datetime import datetime, timezone
from kafka import KafkaProducer

TOPIC = "healthcare-activity-events"
COUNT = int(os.getenv("MESSAGE_COUNT", "100"))

producer = KafkaProducer(
    bootstrap_servers="kafka:9092",
    key_serializer=str.encode,
    value_serializer=lambda v: json.dumps(v).encode(),
    acks="all",
)

start = time.perf_counter()
futures = []
for _ in range(COUNT):
    event = {
        "event_id": str(uuid.uuid4()),
        "event_time": datetime.now(timezone.utc).isoformat(),
        "commune_id": f"COMMUNE_{random.randint(1, 3):03d}",  # test IDs
        "facility_id": f"FACILITY_{random.randint(1, 3):03d}",  # test IDs
        "consultations": random.randint(0, 20),
        "available_beds": random.randint(0, 10),
        "waiting_time_minutes": random.randint(0, 180),
        "data_origin": "SIMULATED",
    }
    futures.append(producer.send(TOPIC, key=event["commune_id"], value=event))

producer.flush()
for f in futures:
    f.get(timeout=30)  # raises if a message failed
elapsed = time.perf_counter() - start
print(f"acknowledged={COUNT} seconds={elapsed:.3f} msg_per_s={COUNT / elapsed:.1f}")
producer.close()

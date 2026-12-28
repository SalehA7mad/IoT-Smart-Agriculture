"""python -m simulator.run history | live"""
import argparse, json, time
from datetime import datetime, timedelta, timezone
from core import db, telemetry
from simulator import mqtt

a = argparse.ArgumentParser()
a.add_argument("mode", choices=["history", "live"]); a.add_argument("--every", type=float, default=10); a.add_argument("--count", type=int, default=0)
a = a.parse_args(); nodes = telemetry.nodes(); now = lambda: datetime.now(timezone.utc)
if a.mode == "history":
    end = now().replace(minute=0, second=0, microsecond=0)
    with db.connect() as conn:
        db.insert(conn, [telemetry.message(n, end - timedelta(hours=h)) for h in range(720) for n in nodes])
    print("30 days written")
else:
    c = mqtt.client(); mqtt.connect(c); c.loop_start(); i = 0
    while not a.count or i < a.count:
        for n in nodes:
            m = telemetry.message(n, now()); c.publish(telemetry.topic(m), json.dumps(m), qos=1).wait_for_publish(10)
        i += 1; print("sent round", i, flush=True); time.sleep(a.every)
    c.disconnect()

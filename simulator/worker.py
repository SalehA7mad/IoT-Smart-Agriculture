"""python -m simulator.worker : subscribe, validate, store (duplicates ignored)."""
import json
from core import db, telemetry
from simulator import mqtt

def on_connect(c, u, flags, reason, props):
    print("connected:", reason, flush=True); c.subscribe(f"farm/{telemetry.FARM}/field/+/node/+/telemetry", qos=1)

def on_message(c, u, msg):
    try:
        m = json.loads(msg.payload); bad = telemetry.error(m)
        if bad: return print("rejected:", bad, flush=True)
        with db.connect() as conn: db.insert(conn, [m])
        print("stored", m["node_id"], m["ts"], flush=True)
    except Exception as e:
        print("error:", e, flush=True)

c = mqtt.client(); c.on_connect, c.on_message = on_connect, on_message
mqtt.connect(c); c.loop_forever()

import os, psycopg
from dotenv import load_dotenv
load_dotenv()
URL = os.getenv("DATABASE_URL")

def connect():
    return psycopg.connect(URL, connect_timeout=10)

def insert(conn, messages):
    rows = [(m["node_id"], m["ts"], d, v, m["confidence"]) for m in messages for d, v in zip(m["depth_cm"], m["vwc"])]
    conn.cursor().executemany("insert into readings values (%s,%s,%s,%s,%s) on conflict do nothing", rows)
    conn.commit()

def recent(field_id):
    with connect() as c:
        cur = c.execute("select r.node_id, r.ts, r.depth_cm, r.vwc from readings r join sensor_nodes n using(node_id) where n.pivot_id=%s order by r.ts desc limit 3000", (field_id,))
        return cur.fetchall()

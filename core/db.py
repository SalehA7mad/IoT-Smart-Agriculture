import os
from dotenv import load_dotenv

load_dotenv()


def _get_url():
    url = os.getenv("DATABASE_URL")
    if url:
        return url
    try:
        import streamlit as st
        return st.secrets.get("DATABASE_URL")
    except Exception:
        return None


URL = _get_url()


def connect():
    url = _get_url()
    if not url:
        raise RuntimeError("DATABASE_URL is not configured.")
    try:
        import psycopg
    except Exception as exc:
        raise RuntimeError("Database driver unavailable in this environment.") from exc
    return psycopg.connect(url, connect_timeout=10)


def insert(conn, messages):
    rows = [
        (m["node_id"], m["ts"], d, v, m["confidence"])
        for m in messages
        for d, v in zip(m["depth_cm"], m["vwc"])
    ]
    conn.cursor().executemany(
        "insert into readings values (%s,%s,%s,%s,%s) on conflict do nothing", rows
    )
    conn.commit()


def recent(field_id):
    with connect() as c:
        cur = c.execute(
            "select r.node_id, r.ts, r.depth_cm, r.vwc from readings r join sensor_nodes n using(node_id) where n.pivot_id=%s order by r.ts desc limit 3000",
            (field_id,),
        )
        return cur.fetchall()

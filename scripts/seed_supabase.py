"""python -m scripts.seed_supabase : load tiles, pixels, pivots and sensor nodes. Safe to re-run."""
import json
from core import data, db, telemetry
from core.geo import pivots
px, pt = data.load(), "ST_SetSRID(ST_MakePoint(%s,%s),4326)"
with db.connect() as conn:
    cur = conn.cursor()
    cur.executemany("insert into tiles values (%s,%s,ST_SetSRID(ST_GeomFromGeoJSON(%s),4326)) on conflict do nothing",
        [(f["properties"]["tile_id"], f["properties"]["area_ha"], json.dumps(f["geometry"])) for f in json.load(open("data/area_tiles_1km.geojson"))["features"]])
    cur.executemany(f"insert into pixels values (%s,%s,%s,%s,{pt}) on conflict do nothing",
        list(px[["pixel_id", "tile_id", "inside_fraction", "area_ha", "lon", "lat"]].itertuples(index=False, name=None)))
    for pid, e, n in pivots(px, 400):
        r = px[(px.center_e_m == e) & (px.center_n_m == n)].iloc[0]
        cur.execute(f"insert into pivots values (%s,400,{pt}) on conflict do nothing", (pid, float(r.lon), float(r.lat)))
    cur.executemany("insert into sensor_nodes(node_id,pivot_id,pixel_id) values (%s,%s,%s) on conflict do nothing",
        [(n["node_id"], n["pivot_id"], n["pixel_id"]) for n in telemetry.nodes()])
    for t in ["tiles", "pixels", "pivots", "sensor_nodes"]:
        print(t, cur.execute(f"select count(*) from {t}").fetchone()[0])

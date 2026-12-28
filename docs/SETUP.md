# Setup (V1.0)
1. Local: install Python 3.12. `pip install -r requirements.txt pytest`, `python -m pytest`, `streamlit run app/main.py`.
2. GitHub: create a private repo and push this folder. Check `.env` is not in it.
3. Render: New > Blueprint > pick the repo. Leave DATABASE_URL empty for now.
4. Supabase: new project. SQL Editor > run `db/schema.sql`. Connect > Session pooler > copy the string.
   Copy `.env.example` to `.env`, set DATABASE_URL, run `python -m scripts.seed_supabase` (expect tiles 170, pixels 15232, pivots 4, sensor_nodes 12).
   Then `python -m simulator.run history`.
5. Render > Environment: set DATABASE_URL to the same string, redeploy.
6. EMQX Cloud: Serverless deployment, spend limit 0, add a username and password. Fill MQTT_* in `.env`.
   Terminal 1: `python -m simulator.worker`. Terminal 2: `python -m simulator.run live`.
   In the app: Irrigation > Sensor feed (refreshes every 10 s).

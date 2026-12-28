# Rules for agents
- Run from the repo root. Test: `python -m pytest`. UI: `streamlit run app/main.py`.
- UI in `app/`, shared code in `core/`, one folder per service in `services/` (params.yaml, engine.py with TITLE, SCOPE, view; features.csv). Services must not import each other.
- Exception: `core/telemetry.py` uses the VRI engine to place nodes.
- params.yaml row: [group, label, min or options, max, default, status].
- IDs: T-*, PX-* come from data files; PV-*, N-*, FARM-001 are proposed. Do not rename without asking.
- Never present simulated data as measured. Never commit `.env`.

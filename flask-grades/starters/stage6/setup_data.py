"""Run once:  python setup_data.py   (builds data/gradebook.json from data/grades.csv)"""
import os

from app import app
import store

records = store.seed_from_csv(
    os.path.join(app.root_path, "data", "grades.csv"),
    app.config["DATA_FILE"],
)
print(f"Created {app.config['DATA_FILE']} with {len(records)} grades.")

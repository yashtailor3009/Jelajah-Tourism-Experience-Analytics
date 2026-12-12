"""
run_all.py
----------
Rebuild every deliverable from the raw Excel files with one command:

    python run_all.py            # data -> SQL warehouse -> models -> PDF report -> tests
    streamlit run app/streamlit_app.py

The PowerPoint deck is built separately with Node.js (see README).
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STEPS = [
    ("Clean data and build the SQL warehouse", ["scripts/build_database.py"]),
    ("Train and evaluate the ML models", ["scripts/train_models.py"]),
    ("Generate the PDF insights report", ["scripts/generate_report.py"]),
    ("Run the test-suite", ["-m", "pytest", "-q", "tests"]),
]

for i, (label, args) in enumerate(STEPS, start=1):
    print(f"\n[{i}/{len(STEPS)}] {label}")
    subprocess.run([sys.executable, *args], cwd=ROOT, check=True)
print("\nAll done. Launch the app with:  streamlit run app/streamlit_app.py")

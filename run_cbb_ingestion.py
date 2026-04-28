import os
import sys
import subprocess
from pathlib import Path

def load_env(file_path):
    if not os.path.exists(file_path):
        return
    with open(file_path) as f:
        for line in f:
            if line.strip() and not line.startswith('#'):
                key, value = line.strip().split('=', 1)
                os.environ[key] = value

if __name__ == "__main__":
    # Load .env from root
    root_dir = Path(__file__).parent
    load_env(root_dir / ".env")
    
    script_path = root_dir / "NILWarehouseandTraining" / "Code" / "ingestion_pipeline_CBBD.py"
    
    # Run with the valuation_engine environment to ensure dependencies are present
    cmd = [
        "uv", "run", "--project", str(root_dir / "valuation_engine"),
        "python", str(script_path)
    ]
    
    print(f"Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=False, text=True)
    sys.exit(result.returncode)

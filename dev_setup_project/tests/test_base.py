import sys
from pathlib import Path

project_path = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(project_path))

test_results_dir_path = project_path / "dev_setup_project" / "test_results"

test_results_dir_path.mkdir(parents=True, exist_ok=True)

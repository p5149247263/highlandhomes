from __future__ import annotations

import sys
from pathlib import Path

try:
    from scripts.train_all import train
except ModuleNotFoundError:
    project_root = Path(__file__).resolve().parents[1]
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))
    from scripts.train_all import train


if __name__ == "__main__":
    metrics = train()
    print("Pipeline completed. Summary:")
    for section, values in metrics.items():
        if isinstance(values, dict) and "best_model" in values:
            print(f"- {section}: {values['best_model']}")

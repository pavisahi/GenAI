from __future__ import annotations

from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = [
    "MainBranch",
    "Country",
    "DevType",
    "YearsCode",
    "LearnCodeAI",
    "AISelect",
    "AISent",
    "AIAcc",
    "AIFrustration",
]


def load_results(path: str | Path) -> pd.DataFrame:
    data = pd.read_csv(path, na_values=["NA"], keep_default_na=True, low_memory=False)
    missing = sorted(set(REQUIRED_COLUMNS) - set(data.columns))
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")
    return data
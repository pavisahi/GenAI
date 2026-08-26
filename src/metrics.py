from __future__ import annotations

import pandas as pd

from .cleaning import CURRENT_AI_RESPONSES


def valid_share(series: pd.Series, values: set[str]) -> float:
    valid = series.dropna()
    return float(valid.isin(values).mean()) if len(valid) else 0.0


def current_ai_adoption(data: pd.DataFrame) -> float:
    return valid_share(data["AISelect"], CURRENT_AI_RESPONSES)


def accuracy_trust(data: pd.DataFrame) -> float:
    return valid_share(data["AIAcc"], {"Highly trust", "Somewhat trust"})


def accuracy_distrust(data: pd.DataFrame) -> float:
    return valid_share(data["AIAcc"], {"Highly distrust", "Somewhat distrust"})


def adoption_trust_gap(data: pd.DataFrame) -> float:
    return current_ai_adoption(data) - accuracy_trust(data)


def grouped_metric(data: pd.DataFrame, group: str, metric) -> pd.DataFrame:
    rows = []
    for label, subset in data.groupby(group, observed=False, dropna=True):
        rows.append({"group": label, "value": metric(subset), "responses": len(subset)})
    return pd.DataFrame(rows, columns=["group", "value", "responses"])


def frustration_shares(data: pd.DataFrame) -> pd.DataFrame:
    responses = data["AIFrustration"].dropna()
    counts = responses.str.split(";").explode().str.strip().value_counts()
    result = counts.rename_axis("frustration").rename("responses").reset_index()
    result["share"] = result["responses"] / len(responses)
    return result
from __future__ import annotations

import pandas as pd


CURRENT_AI_RESPONSES = {
    "Yes, I use AI tools daily",
    "Yes, I use AI tools weekly",
    "Yes, I use AI tools monthly or infrequently",
}
PLANNED_AI_RESPONSE = "No, but I plan to soon"
NO_AI_RESPONSE = "No, and I don't plan to"


def classify_ai_usage(series: pd.Series) -> pd.Series:
    result = pd.Series("Missing", index=series.index, dtype="string")
    result.loc[series.isin(CURRENT_AI_RESPONSES)] = "Current user"
    result.loc[series.eq(PLANNED_AI_RESPONSE)] = "Plans to use"
    result.loc[series.eq(NO_AI_RESPONSE)] = "No current or planned use"
    return result


def add_clean_fields(data: pd.DataFrame) -> pd.DataFrame:
    cleaned = data.copy()
    cleaned["AIUsageGroup"] = classify_ai_usage(cleaned["AISelect"])
    cleaned["YearsCodeNumeric"] = pd.to_numeric(cleaned["YearsCode"], errors="coerce")
    cleaned["ExperienceGroup"] = pd.cut(
        cleaned["YearsCodeNumeric"],
        bins=[-1, 5, 10, 20, float("inf")],
        labels=["1-5 years", "6-10 years", "11-20 years", "21+ years"],
    )
    return cleaned


def split_multi_select(series: pd.Series) -> pd.Series:
    return series.dropna().str.split(";").explode().str.strip()
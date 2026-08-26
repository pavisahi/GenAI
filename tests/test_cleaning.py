import pandas as pd

from src.cleaning import add_clean_fields, classify_ai_usage, split_multi_select


def test_ai_usage_keeps_planners_distinct_from_current_users():
    values = pd.Series([
        "Yes, I use AI tools daily",
        "No, but I plan to soon",
        "No, and I don't plan to",
        pd.NA,
    ])
    assert classify_ai_usage(values).tolist() == [
        "Current user", "Plans to use", "No current or planned use", "Missing"
    ]


def test_na_is_missing_not_no():
    data = pd.DataFrame({"AISelect": [pd.NA], "YearsCode": ["NA"]})
    data["AISelect"] = data["AISelect"].astype("string")
    cleaned = add_clean_fields(data.assign(
        MainBranch=pd.NA, Country=pd.NA, DevType=pd.NA, LearnCodeAI=pd.NA,
        AISent=pd.NA, AIAcc=pd.NA, AIFrustration=pd.NA,
    ))
    assert cleaned.loc[0, "AIUsageGroup"] == "Missing"
    assert pd.isna(cleaned.loc[0, "YearsCodeNumeric"])


def test_multi_select_splits_semicolon_values():
    values = split_multi_select(pd.Series(["first;second", "second", pd.NA]))
    assert values.tolist() == ["first", "second", "second"]
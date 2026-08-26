import pandas as pd

from src.metrics import accuracy_trust, current_ai_adoption, frustration_shares, grouped_metric


def test_metrics_use_question_specific_valid_denominators():
    data = pd.DataFrame({
        "AISelect": ["Yes, I use AI tools daily", "No, but I plan to soon", pd.NA],
        "AIAcc": ["Highly trust", "Highly distrust", pd.NA],
        "AIFrustration": ["one;two", "two", pd.NA],
    })
    assert current_ai_adoption(data) == 0.5
    assert accuracy_trust(data) == 0.5


def test_frustrations_are_counted_per_selected_response():
    data = pd.DataFrame({"AIFrustration": ["one;two", "two", pd.NA]})
    result = frustration_shares(data).set_index("frustration")
    assert result.loc["one", "share"] == 0.5
    assert result.loc["two", "share"] == 1.0


def test_grouped_metric_keeps_schema_when_filter_has_no_groups():
    data = pd.DataFrame({"group": pd.Series([], dtype="string"), "AISelect": pd.Series([], dtype="string")})
    result = grouped_metric(data, "group", current_ai_adoption)
    assert result.columns.tolist() == ["group", "value", "responses"]
import os

from python_ai.insights_ai import build_metrics, generate_insights, heuristic_recommendations


def test_delta_percent_in_metrics():
    rows = [{"subject_id": "s1", "subject_name": "Python", "estimated": 100, "actual": 130}]
    metrics = build_metrics(rows)
    assert metrics[0]["delta_percent"] == 30.0


def test_heuristic_flags_over_time():
    metrics = [
        {"subject_id": "s1", "subject_name": "Python", "estimated_minutes": 100, "actual_minutes": 130, "delta_percent": 30.0}
    ]
    recs = heuristic_recommendations(metrics)
    assert any("Python" in r and "30.0%" in r for r in recs)


def test_generate_insights_no_data():
    out = generate_insights([{"subject_id": "s1", "subject_name": "Python", "estimated": 0, "actual": 0}])
    assert out["source"] == "none"
    assert out["recommendations"]


def test_generate_insights_heuristic_without_api_key(monkeypatch):
    # Garante o caminho de fallback mesmo que o ambiente tenha uma chave.
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    rows = [{"subject_id": "s1", "subject_name": "Redes", "estimated": 60, "actual": 60}]
    out = generate_insights(rows)
    assert out["source"] == "heuristic"
    assert out["items"][0]["delta_percent"] == 0.0

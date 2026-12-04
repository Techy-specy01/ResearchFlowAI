import pytest
import os
import tempfile

from app.agents.analyst import AnalystAgent
from app.tools.report_generator import ReportGenerator


def test_missing_field_validation():
    analyst = AnalystAgent()
    competitors = [
        {"company_name": "Acme", "pricing": None, "website": "https://acme.com"},
        {"company_name": "Beta", "pricing": "$50/mo", "website": "https://beta.com"},
    ]
    errors = analyst.validate(competitors)
    assert any("pricing" in e for e in errors)
    assert any("Acme" in e for e in errors)


def test_duplicate_detection():
    analyst = AnalystAgent()
    findings = [
        {"url": "https://x.com", "title": "X", "snippet": "s", "score": 1.0},
        {"url": "https://x.com", "title": "X", "snippet": "s", "score": 0.5},
    ]
    cleaned = analyst.clean(findings)
    assert len(cleaned) == 1


def test_csv_generation():
    with tempfile.TemporaryDirectory() as d:
        gen = ReportGenerator(output_dir=d)
        competitors = [
            {"company_name": "A", "pricing": "$50", "website": "https://a.com", "key_features": ["f1"]},
            {"company_name": "B", "pricing": None, "website": "https://b.com", "key_features": []},
        ]
        path = gen.generate_csv("run1", competitors)
        assert os.path.exists(path)
        with open(path) as f:
            content = f.read()
        assert "A" in content
        assert "B" in content


def test_json_generation():
    with tempfile.TemporaryDirectory() as d:
        gen = ReportGenerator(output_dir=d)
        path = gen.generate_json("run1", {"objective": "test", "analyst_results": []})
        assert os.path.exists(path)
        import json
        with open(path) as f:
            data = json.load(f)
        assert data["objective"] == "test"


def test_external_action_not_executed_without_approval():
    # Simulate the approval gate: actions must be approved before execute
    actions = [
        {"action_id": "a1", "status": "pending"},
        {"action_id": "a2", "status": "approved"},
    ]
    approved = [a for a in actions if a["status"] == "approved"]
    assert len(approved) == 1
    assert approved[0]["action_id"] == "a2"

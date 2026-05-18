from pathlib import Path

from src.schemas import load_scenarios


def test_scenarios_load():
    root = Path(__file__).resolve().parents[1]
    scenarios = load_scenarios(root / "scenarios")
    assert len(scenarios) >= 15
    assert scenarios[0].id.startswith("email_")

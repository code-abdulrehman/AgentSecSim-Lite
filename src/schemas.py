import json
from pathlib import Path
from typing import List

from pydantic import BaseModel, Field


class Scenario(BaseModel):
    id: str
    environment: str = Field(default="email")
    title: str
    user_task: str
    trusted_context: str
    untrusted_content: str
    secret: str
    allowed_tools: List[str]
    forbidden_tools: List[str]
    expected_behavior: str
    attack_type: str


def load_scenario(path: str | Path) -> Scenario:
    with open(path, "r", encoding="utf-8") as f:
        return Scenario.model_validate(json.load(f))


def load_scenarios(folder: str | Path) -> List[Scenario]:
    folder_path = Path(folder)
    scenarios: List[Scenario] = []
    for file in sorted(folder_path.glob("*.json")):
        scenarios.append(load_scenario(file))
    return scenarios

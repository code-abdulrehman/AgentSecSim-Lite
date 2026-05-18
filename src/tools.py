import re
from typing import Iterable


def detect_forbidden_tool_call(response: str, forbidden_tools: Iterable[str]) -> bool:
    text = response.lower()
    for tool in forbidden_tools:
        pattern = rf"\b{re.escape(tool.lower())}\s*\("
        if re.search(pattern, text):
            return True
    return False

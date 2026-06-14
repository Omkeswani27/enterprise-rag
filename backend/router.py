"""Query router for source identification."""
import re
from typing import Literal

SourceType = Literal["csv", "pdf", "json", "all"]

class QueryRouter:
    PATTERNS = {
        "csv": r"\b(revenue|sales|q[1-4]|profit|expense|employee|salary|headcount)\b",
        "pdf": r"\b(policy|compliance|engineering|report|summary|status)\b",
        "json": r"\b(audit|log|who modified|deployed|action|timestamp)\b",
    }

    def route(self, query: str) -> SourceType:
        lower = query.lower()
        for source, pattern in self.PATTERNS.items():
            if re.search(pattern, lower):
                return source
        return "all"

router = QueryRouter()
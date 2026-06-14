"""Role-Based Access Control."""
import json
from typing import Optional, Dict
from backend.config import settings

class RBAC:
    def __init__(self):
        with open(settings.roles_file) as f:
            self.users = json.load(f)

    def get_department(self, username: str) -> Optional[str]:
        user = self.users.get(username)
        return user.get("department") if user else None

    def has_access(self, username: str, doc_metadata: Dict) -> bool:
        user_dept = self.get_department(username)
        if not user_dept:
            return False
        if user_dept == "all":
            return True
        doc_dept = doc_metadata.get("department", "all")
        return doc_dept == "all" or doc_dept == user_dept

rbac = RBAC()
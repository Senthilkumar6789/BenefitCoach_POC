"""
Loads all JSON data files into memory at startup.
Provides typed accessors used by services.
"""
import json
import logging
from pathlib import Path
from functools import lru_cache

from app.config import settings
from app.models.employee import (
    Employee, EmployeeEnrollment, EmployeeDependents,
    BenefitAccount, ClaimsUsage, DocumentTracking, UserContext,
)

logger = logging.getLogger(__name__)


def _load(filename: str) -> list | dict:
    path = Path(settings.data_dir) / filename
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


class DataStore:
    """In-memory store for all JSON data, loaded once at startup."""

    def __init__(self):
        raw_employees: list[dict] = _load("employees.json")
        raw_enrollments: list[dict] = _load("enrollments.json")
        raw_dependents: list[dict] = _load("dependents.json")
        raw_accounts: list[dict] = _load("benefit_accounts.json")
        raw_claims: list[dict] = _load("claims_usage_data.json")
        raw_docs: list[dict] = _load("document_tracking.json")
        self.plans_raw: dict = _load("plans.json")

        self.employees: dict[str, Employee] = {
            e["employee_id"]: Employee(**e) for e in raw_employees
        }
        self.enrollments: dict[str, EmployeeEnrollment] = {
            e["employee_id"]: EmployeeEnrollment(**e) for e in raw_enrollments
        }
        self.dependents: dict[str, EmployeeDependents] = {
            d["employee_id"]: EmployeeDependents(**d) for d in raw_dependents
        }
        # accounts: one employee can have multiple accounts
        self.accounts: dict[str, list[BenefitAccount]] = {}
        for a in raw_accounts:
            self.accounts.setdefault(a["employee_id"], []).append(BenefitAccount(**a))

        self.claims: dict[str, list[ClaimsUsage]] = {}
        for c in raw_claims:
            self.claims.setdefault(c["employee_id"], []).append(ClaimsUsage(**c))

        self.documents: dict[str, DocumentTracking] = {
            d["employee_id"]: DocumentTracking(**d) for d in raw_docs
        }

        logger.info(
            "DataStore loaded: %d employees, %d plans",
            len(self.employees),
            len(self.plans_raw.get("plans", [])),
        )

    def get_user_context(self, employee_id: str) -> UserContext | None:
        emp = self.employees.get(employee_id)
        if not emp:
            return None
        enrollment = self.enrollments.get(employee_id)
        dep = self.dependents.get(employee_id)
        docs = self.documents.get(
            employee_id,
            DocumentTracking(employee_id=employee_id),
        )
        return UserContext(
            employee=emp,
            enrollments=enrollment.enrollments if enrollment else [],
            dependents=dep.dependents if dep else [],
            accounts=self.accounts.get(employee_id, []),
            claims=self.claims.get(employee_id, []),
            documents=docs,
        )

    def get_all_plans(self) -> list[dict]:
        return self.plans_raw.get("plans", [])
    
    def get_all_point_solutions(self) -> list[dict]:
        """Return all point solution programs (EAP, wellness, etc.)"""
        return self.plans_raw.get("point_solutions", [])

    def get_plan_by_id(self, plan_id: str) -> dict | None:
        return next(
            (p for p in self.get_all_plans() if p["plan_id"] == plan_id), None
        )
    
    def get_point_solution_by_id(self, program_id: str) -> dict | None:
        """Get a specific point solution program by ID"""
        return next(
            (p for p in self.get_all_point_solutions() if p["program_id"] == program_id), None
        )

    def add_dependent(self, employee_id: str, dependent: dict) -> bool:
        if employee_id not in self.employees:
            return False
        if employee_id not in self.dependents:
            self.dependents[employee_id] = EmployeeDependents(
                employee_id=employee_id, dependents=[]
            )
        from app.models.employee import Dependent
        self.dependents[employee_id].dependents.append(Dependent(**dependent))
        return True

    def track_document(self, employee_id: str, doc_name: str) -> bool:
        if employee_id not in self.employees:
            return False
        if employee_id not in self.documents:
            self.documents[employee_id] = DocumentTracking(employee_id=employee_id)
        self.documents[employee_id].submitted_documents.append(doc_name)
        # remove from pending if present
        pending = self.documents[employee_id].pending_documents
        if doc_name in pending:
            pending.remove(doc_name)
        return True

    def update_contribution(self, employee_id: str, account_type: str, amount: float) -> bool:
        accounts = self.accounts.get(employee_id, [])
        for acc in accounts:
            if acc.account_type.lower() == account_type.lower():
                acc.annual_contribution = amount
                return True
        return False


@lru_cache(maxsize=1)
def get_data_store() -> DataStore:
    return DataStore()

"""
Pydantic models that mirror the JSON data files.
Used for type-safe access throughout the app.
"""
from pydantic import BaseModel
from typing import Any, Optional


class Employee(BaseModel):
    employee_id: str
    name: str
    email: str
    age: int
    department: str
    location: str
    salary: float
    marital_status: str
    hire_date: str


class Enrollment(BaseModel):
    plan_id: str
    coverage_tier: Optional[str] = None
    status: str
    annual_contribution: Optional[float] = None
    coverage_multiplier: Optional[int] = None


class EmployeeEnrollment(BaseModel):
    employee_id: str
    plan_year: int
    enrollments: list[Enrollment]


class Dependent(BaseModel):
    name: str
    relationship: str
    age: int


class EmployeeDependents(BaseModel):
    employee_id: str
    dependents: list[Dependent]


class BenefitAccount(BaseModel):
    employee_id: str
    account_type: str
    balance: float
    annual_contribution: float
    employer_contribution: Optional[float] = None


class ClaimsUsage(BaseModel):
    employee_id: str
    plan_id: str
    deductible_used: float
    out_of_pocket_used: float


class DocumentTracking(BaseModel):
    employee_id: str
    submitted_documents: list[str] = []
    pending_documents: list[str] = []


class UserContext(BaseModel):
    """Aggregated view of a single employee — injected into LLM prompts."""
    employee: Employee
    enrollments: list[Enrollment] = []
    dependents: list[Dependent] = []
    accounts: list[BenefitAccount] = []
    claims: list[ClaimsUsage] = []
    documents: DocumentTracking

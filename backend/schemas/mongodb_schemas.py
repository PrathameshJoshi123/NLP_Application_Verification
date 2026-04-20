"""
MongoDB schema models for welfare verification.

This module defines typed document schemas for:
- Schemes collection
- Demo identity/supporting collections used for cross-checking
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Type

from pydantic import BaseModel, ConfigDict, Field


# -----------------------------------------------------------------------------
# Base models
# -----------------------------------------------------------------------------


class MongoDocumentModel(BaseModel):
    """Base schema for MongoDB documents with `_id` alias handling."""

    model_config = ConfigDict(populate_by_name=True, extra="forbid")

    id: str = Field(alias="_id")

    def to_mongo(self) -> Dict[str, Any]:
        """Return document in MongoDB-ready format."""
        return self.model_dump(by_alias=True)


class Address(BaseModel):
    """Standardized postal address."""

    model_config = ConfigDict(extra="forbid")

    house: str | None = None
    street: str | None = None
    village: str | None = None
    district: str
    state: str
    pincode: str | None = None


# -----------------------------------------------------------------------------
# Schemes collection
# -----------------------------------------------------------------------------


class EligibilityRule(BaseModel):
    model_config = ConfigDict(extra="forbid")

    field: str
    operator: str
    value: Any
    description: str


class RequiredDocument(BaseModel):
    model_config = ConfigDict(extra="forbid")

    type: str
    mandatory: bool = True


class DecisionLogic(BaseModel):
    model_config = ConfigDict(extra="forbid")

    approval_strategy: str
    risk_threshold: float


class SchemeDocument(MongoDocumentModel):
    name: str
    code: str
    description: str
    state: str
    category: str
    eligibility_rules: List[EligibilityRule]
    required_documents: List[RequiredDocument]
    decision_logic: DecisionLogic
    created_at: datetime
    updated_at: datetime


# -----------------------------------------------------------------------------
# Demo cross-check collections
# -----------------------------------------------------------------------------


class AadhaarDocument(MongoDocumentModel):
    aadhaar_number: str
    name: str
    dob: str
    gender: str
    address: Address
    mobile: str
    linked_pan: str


class PanDocument(MongoDocumentModel):
    pan_number: str
    name: str
    dob: str
    father_name: str
    category: str
    linked_aadhaar: str


class RationCardMember(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    age: int
    relation: str


class RationCardDocument(MongoDocumentModel):
    ration_card_number: str
    head_of_family: str
    family_members: List[RationCardMember]
    category: str
    address: Address


class DomicileDocument(MongoDocumentModel):
    certificate_number: str
    name: str
    state: str
    district: str
    issue_date: str
    valid_till: str


class IncomeDocument(MongoDocumentModel):
    certificate_number: str
    name: str
    annual_income: int
    monthly_income: int
    issued_by: str
    issue_date: str


class LandRecordDocument(MongoDocumentModel):
    owner_name: str
    survey_number: str
    area_in_acres: float
    land_type: str
    district: str
    state: str


class BankDocument(MongoDocumentModel):
    account_number: str
    ifsc: str
    name: str
    aadhaar_linked: bool
    bank_name: str
    branch: str


class VoterDocument(MongoDocumentModel):
    voter_id: str
    name: str
    age: int
    gender: str
    address: Address


class DrivingLicenseDocument(MongoDocumentModel):
    license_number: str
    name: str
    dob: str
    address: str
    valid_till: str


class PensionDocument(MongoDocumentModel):
    beneficiary_name: str
    scheme_name: str
    monthly_pension: int
    status: str
    district: str
    state: str


# -----------------------------------------------------------------------------
# Collection registry
# -----------------------------------------------------------------------------


SCHEMA_REGISTRY: Dict[str, Type[MongoDocumentModel]] = {
    "schemes": SchemeDocument,
    "aadhaar_db": AadhaarDocument,
    "pan_db": PanDocument,
    "ration_card_db": RationCardDocument,
    "domicile_db": DomicileDocument,
    "income_db": IncomeDocument,
    "land_records_db": LandRecordDocument,
    "bank_db": BankDocument,
    "voter_db": VoterDocument,
    "dl_db": DrivingLicenseDocument,
    "pension_db": PensionDocument,
}

"""
Backend Schemas Package

Contains Pydantic schemas and response models for data validation
and API responses.
"""

from .mongodb_schemas import (
	SCHEMA_REGISTRY,
	AadhaarDocument,
	BankDocument,
	DecisionLogic,
	DomicileDocument,
	DrivingLicenseDocument,
	EligibilityRule,
	IncomeDocument,
	LandRecordDocument,
	MongoDocumentModel,
	PanDocument,
	PensionDocument,
	RationCardDocument,
	RequiredDocument,
	SchemeDocument,
	VoterDocument,
)

__all__ = [
	"MongoDocumentModel",
	"EligibilityRule",
	"RequiredDocument",
	"DecisionLogic",
	"SchemeDocument",
	"AadhaarDocument",
	"PanDocument",
	"RationCardDocument",
	"DomicileDocument",
	"IncomeDocument",
	"LandRecordDocument",
	"BankDocument",
	"VoterDocument",
	"DrivingLicenseDocument",
	"PensionDocument",
	"SCHEMA_REGISTRY",
]

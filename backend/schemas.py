"""Request and response models. Pydantic performs the input validation."""

from datetime import date
from enum import Enum
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, StringConstraints, model_validator

EARLIEST_DATE = date(2000, 1, 1)


class Status(str, Enum):
    APPLIED = "Applied"
    SELECTED = "Selected"
    REJECTED = "Rejected"


def check_applied_date(value: date) -> date:
    if value > date.today():
        raise ValueError("applied_date cannot be in the future")
    if value < EARLIEST_DATE:
        raise ValueError(f"applied_date cannot be before {EARLIEST_DATE.isoformat()}")
    return value


ScholarshipName = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=3, max_length=150)
]
Provider = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=2, max_length=100)
]
AppliedDate = Annotated[date, AfterValidator(check_applied_date)]


class ApplicationIn(BaseModel):
    """Body of POST and PUT: every field of a record except its id."""

    model_config = ConfigDict(extra="forbid")

    scholarship_name: ScholarshipName
    provider: Provider
    applied_date: AppliedDate
    status: Status = Status.APPLIED


class ApplicationPatch(BaseModel):
    """Body of PATCH: only the fields that should change."""

    model_config = ConfigDict(extra="forbid")

    scholarship_name: ScholarshipName | None = None
    provider: Provider | None = None
    applied_date: AppliedDate | None = None
    status: Status | None = None

    @model_validator(mode="after")
    def require_a_change(self) -> "ApplicationPatch":
        if not self.model_dump(exclude_none=True):
            raise ValueError("provide at least one field to update")
        return self


class ApplicationOut(BaseModel):
    application_id: int
    scholarship_name: str
    provider: str
    applied_date: date
    status: Status


class TotalOut(BaseModel):
    total: int


class CommonProviderOut(BaseModel):
    """More than one provider is returned when there is a tie."""

    providers: list[str]
    applications: int = Field(description="Number of applications made to each provider listed")


class StatusSummaryOut(BaseModel):
    Applied: int
    Selected: int
    Rejected: int

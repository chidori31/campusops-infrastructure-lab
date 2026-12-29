from datetime import datetime
from typing import Annotated, TypeVar

from pydantic import BaseModel, BeforeValidator, ConfigDict, EmailStr, Field
from pydantic.json_schema import SkipJsonSchema


def reject_null(value: object) -> object:
    if value is None:
        raise ValueError("Omit the field to keep its value. It cannot be null.")
    return value


# An omitted PATCH field gets an internal default that exclude_unset skips.
# Explicit null must fail validation for a NOT NULL column, also in OpenAPI.
T = TypeVar("T")
IfPresent = Annotated[
    T | SkipJsonSchema[None],
    BeforeValidator(reject_null),
    Field(default_factory=lambda: None),
]


class EmployeeCreate(BaseModel):
    username: str = Field(
        min_length=2,
        max_length=100,
        pattern=r"^[a-zA-Z0-9._-]+$",
    )

    full_name: str = Field(
        min_length=2,
        max_length=255,
    )

    email: EmailStr

    department: str | None = Field(
        default=None,
        max_length=100,
    )


class EmployeeUpdate(BaseModel):
    full_name: IfPresent[str] = Field(
        min_length=2,
        max_length=255,
    )

    email: IfPresent[EmailStr]

    department: str | None = Field(
        default=None,
        max_length=100,
    )

    active: IfPresent[bool]


class EmployeeRead(BaseModel):
    id: int
    username: str
    full_name: str
    email: EmailStr
    department: str | None
    active: bool
    ad_dn: str | None
    role: str
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )


class DeviceCreate(BaseModel):
    hostname: str = Field(
        min_length=1,
        max_length=100,
    )

    serial_number: str | None = Field(
        default=None,
        max_length=100,
    )

    device_type: str = Field(
        min_length=2,
        max_length=50,
    )

    operating_system: str | None = Field(
        default=None,
        max_length=100,
    )

    status: str = Field(
        default="active",
        max_length=50,
    )

    ip_address: str | None = Field(
        default=None,
        max_length=45,
    )

    owner_id: int | None = None


class DeviceUpdate(BaseModel):
    serial_number: str | None = Field(default=None, max_length=100)
    operating_system: str | None = Field(default=None, max_length=100)
    status: IfPresent[str] = Field(max_length=50)
    ip_address: str | None = Field(default=None, max_length=45)
    owner_id: int | None = None


class DeviceRead(BaseModel):
    id: int
    hostname: str
    serial_number: str | None
    device_type: str
    operating_system: str | None
    status: str
    ip_address: str | None
    owner_id: int | None
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )


class TicketCreate(BaseModel):
    title: str = Field(
        min_length=3,
        max_length=255,
    )

    description: str = Field(
        min_length=5,
    )

    priority: str = Field(
        default="normal",
        pattern=r"^(low|normal|high|critical)$",
    )

    author_id: int
    assigned_to_id: int | None = None


class TicketUpdate(BaseModel):
    title: IfPresent[str] = Field(
        min_length=3,
        max_length=255,
    )

    description: IfPresent[str] = Field(
        min_length=5,
    )

    priority: IfPresent[str] = Field(
        pattern=r"^(low|normal|high|critical)$",
    )

    status: IfPresent[str] = Field(
        pattern=r"^(open|in_progress|resolved|closed)$",
    )

    assigned_to_id: int | None = None


class TicketRead(BaseModel):
    id: int
    title: str
    description: str
    priority: str
    status: str
    author_id: int
    assigned_to_id: int | None
    created_at: datetime
    closed_at: datetime | None

    model_config = ConfigDict(
        from_attributes=True,
    )

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AttributeBase(BaseModel):
    company_name: str
    description: str | None = None
    payment_frequency: str | None = None
    experience: str
    employment_type: str
    hours: str
    schedule: str
    work_format: str
    skills: list[str] = []


class AttributeCreate(AttributeBase):
    vacancy_id: int | None = None


class AttributeUpdate(BaseModel):
    company_name: str | None = None
    description: str | None = None
    payment_frequency: str | None = None
    experience: str | None = None
    employment_type: str | None = None
    hours: str | None = None
    schedule: str | None = None
    work_format: str | None = None
    skills: list[str] | None = None
    vacancy_id: int | None = None


class AttributeSchema(AttributeBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    vacancy_id: int | None
    created_at: datetime
    updated_at: datetime

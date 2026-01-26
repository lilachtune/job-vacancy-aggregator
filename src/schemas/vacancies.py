from datetime import datetime

from pydantic import BaseModel, ConfigDict

from src.schemas.attributes import AttributeSchema


class VacancyBase(BaseModel):
    name: str
    website_name: str
    salary: str | None = None
    website_url: str
    original_text: str | None = None


class VacancyCreate(VacancyBase):
    job_id: int | None = None


class VacancyUpdate(BaseModel):
    name: str | None = None
    website_name: str | None = None
    salary: str | None = None
    website_url: str | None = None
    original_text: str | None = None
    job_id: int | None = None


class VacancySchema(VacancyBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    job_id: int | None
    created_at: datetime
    updated_at: datetime


class VacancyWithAttributesSchema(VacancySchema):
    attributes: list[AttributeSchema] = []

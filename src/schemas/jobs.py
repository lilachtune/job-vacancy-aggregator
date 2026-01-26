from datetime import datetime

from pydantic import BaseModel, ConfigDict

from src.schemas.vacancies import VacancySchema


class JobBase(BaseModel):
    name: str


class JobCreate(JobBase):
    pass


class JobUpdate(BaseModel):
    name: str | None = None


class JobSchema(JobBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime


class JobWithVacanciesSchema(JobSchema):
    vacancies: list[VacancySchema] = []

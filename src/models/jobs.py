from tortoise import fields
from tortoise.models import Model

from src.models.vacancies import Vacancy


class Job(Model):
    id = fields.IntField(pk=True)
    name = fields.CharField(max_length=255)
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)

    vacancies = fields.ReverseRelation[Vacancy]

    def __str__(self):
        return self.name

    class Meta:
        table = "jobs"

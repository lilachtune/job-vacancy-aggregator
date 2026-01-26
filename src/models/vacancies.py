from tortoise import fields
from tortoise.models import Model

from src.models.attributes import Attributes


class Vacancy(Model):
    id = fields.IntField(pk=True)
    job_id = fields.ForeignKeyField("models.Job", related_name="vacancies", null=True)
    name = fields.CharField(max_length=500)
    website_name = fields.CharField(max_length=255)
    salary = fields.CharField(max_length=500, null=True)
    website_url = fields.CharField(max_length=1000)
    original_text = fields.TextField(null=True)
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)

    attributes = fields.ReverseRelation[Attributes]

    def __str__(self):
        return f"Vacancy for job {self.name} on {self.website_name}"

    class Meta:
        table = "vacancies"

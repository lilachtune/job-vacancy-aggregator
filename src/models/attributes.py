from tortoise import fields
from tortoise.models import Model


class Attributes(Model):
    id = fields.IntField(pk=True)
    vacancy_id = fields.ForeignKeyField(
        "models.Vacancy", related_name="attributes", null=True
    )
    company_name = fields.CharField(max_length=500)
    description = fields.TextField(null=True)
    payment_frequency = fields.CharField(max_length=500, null=True)
    experience = fields.CharField(max_length=500)
    employment_type = fields.CharField(max_length=500)
    hours = fields.CharField(max_length=500)
    schedule = fields.CharField(max_length=500)
    work_format = fields.CharField(max_length=500)
    skills = fields.JSONField(default=list)
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)

    def __str__(self):
        return f"{self.company_name}: {self.description}"

    class Meta:
        table = "attributes"

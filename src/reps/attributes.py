from src.models.attributes import Attributes
from src.repositories.base import BaseRepository


class AttributeRepository(BaseRepository[Attributes]):
    def __init__(self):
        super().__init__(Attributes)

    async def get_by_vacancy_id(self, vacancy_id: int) -> list[Attributes]:
        return await self.model.filter(vacancy_id=vacancy_id).all()

    async def get_by_company_name(self, company_name: str) -> list[Attributes]:
        return await self.model.filter(company_name=company_name).all()

    async def search_by_skills(self, skill: str) -> list[Attributes]:
        return await self.model.filter(skills__contains=skill).all()

    async def get_by_experience(self, experience: str) -> list[Attributes]:
        return await self.model.filter(experience=experience).all()

    async def get_by_work_format(self, work_format: str) -> list[Attributes]:
        return await self.model.filter(work_format=work_format).all()

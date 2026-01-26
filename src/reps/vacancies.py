from src.models.vacancies import Vacancy
from src.repositories.base import BaseRepository


class VacancyRepository(BaseRepository[Vacancy]):
    def __init__(self):
        super().__init__(Vacancy)

    async def get_by_website(self, website_name: str) -> list[Vacancy]:
        return await self.model.filter(website_name=website_name).all()

    async def get_with_attributes(self, id: int) -> Vacancy | None:
        return await self.model.filter(id=id).prefetch_related("attributes").first()

    async def get_by_job_id(self, job_id: int) -> list[Vacancy]:
        return await self.model.filter(job_id=job_id).all()

    async def get_by_salary_range(
        self, min_salary: float, max_salary: float
    ) -> list[Vacancy]:
        return await self.model.filter(
            salary__gte=min_salary, salary__lte=max_salary
        ).all()

    async def search_by_name(self, query: str) -> list[Vacancy]:
        return await self.model.filter(name__icontains=query).all()

    async def get_all_with_attributes(
        self, limit: int | None = None, offset: int = 0
    ) -> list[Vacancy]:
        query = self.model.all().prefetch_related("attributes")
        if limit:
            query = query.limit(limit)
        if offset:
            query = query.offset(offset)
        return await query

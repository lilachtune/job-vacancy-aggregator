from src.models.jobs import Job
from src.repositories.base import BaseRepository


class JobRepository(BaseRepository[Job]):
    def __init__(self):
        super().__init__(Job)

    async def get_by_name(self, name: str) -> Job | None:
        return await self.model.filter(name=name).first()

    async def get_with_vacancies(self, id: int) -> Job | None:
        return await self.model.filter(id=id).prefetch_related("vacancies").first()

    async def search_by_name(self, query: str) -> list[Job]:
        return await self.model.filter(name__icontains=query).all()

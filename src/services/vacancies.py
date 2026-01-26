import structlog

from src.repositories.vacancies import VacancyRepository
from src.schemas.vacancies import (
    VacancyCreate,
    VacancySchema,
    VacancyUpdate,
    VacancyWithAttributesSchema,
)

log = structlog.get_logger(__name__)


class VacancyService:
    def __init__(self):
        self.repository = VacancyRepository()

    async def get_by_id(self, id: int) -> VacancySchema | None:
        vacancy = await self.repository.get_by_id(id)
        if not vacancy:
            return None
        return VacancySchema.model_validate(vacancy)

    async def get_with_attributes(self, id: int) -> VacancyWithAttributesSchema | None:
        vacancy = await self.repository.get_with_attributes(id)
        if not vacancy:
            return None
        return VacancyWithAttributesSchema.model_validate(vacancy)

    async def get_all(
        self, limit: int | None = None, offset: int = 0
    ) -> list[VacancySchema]:
        vacancies = await self.repository.get_all(limit=limit, offset=offset)
        return [VacancySchema.model_validate(vacancy) for vacancy in vacancies]

    async def get_all_with_attributes(
        self, limit: int | None = None, offset: int = 0
    ) -> list[VacancyWithAttributesSchema]:
        vacancies = await self.repository.get_all_with_attributes(
            limit=limit, offset=offset
        )
        return [
            VacancyWithAttributesSchema.model_validate(vacancy) for vacancy in vacancies
        ]

    async def create(self, data: VacancyCreate) -> VacancySchema:
        log.info("Creating new vacancy", name=data.name, website=data.website_name)
        vacancy = await self.repository.create(**data.model_dump())
        log.info("Vacancy created", vacancy_id=vacancy.id, name=vacancy.name)
        return VacancySchema.model_validate(vacancy)

    async def update(self, id: int, data: VacancyUpdate) -> VacancySchema | None:
        log.info("Updating vacancy", vacancy_id=id)
        update_data = data.model_dump(exclude_unset=True)
        vacancy = await self.repository.update(id, **update_data)
        if not vacancy:
            log.warning("Vacancy not found for update", vacancy_id=id)
            return None
        log.info("Vacancy updated", vacancy_id=vacancy.id)
        return VacancySchema.model_validate(vacancy)

    async def delete(self, id: int) -> bool:
        log.info("Deleting vacancy", vacancy_id=id)
        result = await self.repository.delete(id)
        if result:
            log.info("Vacancy deleted", vacancy_id=id)
        else:
            log.warning("Vacancy not found for deletion", vacancy_id=id)
        return result

    async def get_by_website(self, website_name: str) -> list[VacancySchema]:
        log.info("Getting vacancies by website", website=website_name)
        vacancies = await self.repository.get_by_website(website_name)
        return [VacancySchema.model_validate(vacancy) for vacancy in vacancies]

    async def get_by_job_id(self, job_id: int) -> list[VacancySchema]:
        log.info("Getting vacancies by job", job_id=job_id)
        vacancies = await self.repository.get_by_job_id(job_id)
        return [VacancySchema.model_validate(vacancy) for vacancy in vacancies]

    async def get_by_salary_range(
        self, min_salary: float, max_salary: float
    ) -> list[VacancySchema]:
        log.info("Getting vacancies by salary range", min=min_salary, max=max_salary)
        vacancies = await self.repository.get_by_salary_range(min_salary, max_salary)
        return [VacancySchema.model_validate(vacancy) for vacancy in vacancies]

    async def search_by_name(self, query: str) -> list[VacancySchema]:
        log.info("Searching vacancies by name", query=query)
        vacancies = await self.repository.search_by_name(query)
        return [VacancySchema.model_validate(vacancy) for vacancy in vacancies]

    async def count(self) -> int:
        return await self.repository.count()

import structlog

from src.repositories.jobs import JobRepository
from src.schemas.jobs import JobCreate, JobSchema, JobUpdate, JobWithVacanciesSchema

log = structlog.get_logger(__name__)


class JobService:
    def __init__(self):
        self.repository = JobRepository()

    async def get_by_id(self, id: int) -> JobSchema | None:
        job = await self.repository.get_by_id(id)
        if not job:
            return None
        return JobSchema.model_validate(job)

    async def get_with_vacancies(self, id: int) -> JobWithVacanciesSchema | None:
        job = await self.repository.get_with_vacancies(id)
        if not job:
            return None
        return JobWithVacanciesSchema.model_validate(job)

    async def get_all(
        self, limit: int | None = None, offset: int = 0
    ) -> list[JobSchema]:
        jobs = await self.repository.get_all(limit=limit, offset=offset)
        return [JobSchema.model_validate(job) for job in jobs]

    async def create(self, data: JobCreate) -> JobSchema:
        log.info("Creating new job", name=data.name)
        job = await self.repository.create(**data.model_dump())
        log.info("Job created", job_id=job.id, name=job.name)
        return JobSchema.model_validate(job)

    async def update(self, id: int, data: JobUpdate) -> JobSchema | None:
        log.info("Updating job", job_id=id)
        update_data = data.model_dump(exclude_unset=True)
        job = await self.repository.update(id, **update_data)
        if not job:
            log.warning("Job not found for update", job_id=id)
            return None
        log.info("Job updated", job_id=job.id)
        return JobSchema.model_validate(job)

    async def delete(self, id: int) -> bool:
        log.info("Deleting job", job_id=id)
        result = await self.repository.delete(id)
        if result:
            log.info("Job deleted", job_id=id)
        else:
            log.warning("Job not found for deletion", job_id=id)
        return result

    async def search_by_name(self, query: str) -> list[JobSchema]:
        log.info("Searching jobs by name", query=query)
        jobs = await self.repository.search_by_name(query)
        return [JobSchema.model_validate(job) for job in jobs]

    async def get_by_name(self, name: str) -> JobSchema | None:
        job = await self.repository.get_by_name(name)
        if not job:
            return None
        return JobSchema.model_validate(job)

    async def count(self) -> int:
        return await self.repository.count()

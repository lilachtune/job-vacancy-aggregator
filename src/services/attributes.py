import structlog

from src.repositories.attributes import AttributeRepository
from src.schemas.attributes import AttributeCreate, AttributeSchema, AttributeUpdate

log = structlog.get_logger(__name__)


class AttributeService:
    def __init__(self):
        self.repository = AttributeRepository()

    async def get_by_id(self, id: int) -> AttributeSchema | None:
        attribute = await self.repository.get_by_id(id)
        if not attribute:
            return None
        return AttributeSchema.model_validate(attribute)

    async def get_all(
        self, limit: int | None = None, offset: int = 0
    ) -> list[AttributeSchema]:
        attributes = await self.repository.get_all(limit=limit, offset=offset)
        return [AttributeSchema.model_validate(attr) for attr in attributes]

    async def create(self, data: AttributeCreate) -> AttributeSchema:
        log.info("Creating new attribute", company=data.company_name)
        attribute = await self.repository.create(**data.model_dump())
        log.info("Attribute created", attribute_id=attribute.id)
        return AttributeSchema.model_validate(attribute)

    async def update(self, id: int, data: AttributeUpdate) -> AttributeSchema | None:
        log.info("Updating attribute", attribute_id=id)
        update_data = data.model_dump(exclude_unset=True)
        attribute = await self.repository.update(id, **update_data)
        if not attribute:
            log.warning("Attribute not found for update", attribute_id=id)
            return None
        log.info("Attribute updated", attribute_id=attribute.id)
        return AttributeSchema.model_validate(attribute)

    async def delete(self, id: int) -> bool:
        log.info("Deleting attribute", attribute_id=id)
        result = await self.repository.delete(id)
        if result:
            log.info("Attribute deleted", attribute_id=id)
        else:
            log.warning("Attribute not found for deletion", attribute_id=id)
        return result

    async def get_by_vacancy_id(self, vacancy_id: int) -> list[AttributeSchema]:
        log.info("Getting attributes by vacancy", vacancy_id=vacancy_id)
        attributes = await self.repository.get_by_vacancy_id(vacancy_id)
        return [AttributeSchema.model_validate(attr) for attr in attributes]

    async def get_by_company_name(self, company_name: str) -> list[AttributeSchema]:
        log.info("Getting attributes by company", company=company_name)
        attributes = await self.repository.get_by_company_name(company_name)
        return [AttributeSchema.model_validate(attr) for attr in attributes]

    async def search_by_skills(self, skill: str) -> list[AttributeSchema]:
        log.info("Searching attributes by skill", skill=skill)
        attributes = await self.repository.search_by_skills(skill)
        return [AttributeSchema.model_validate(attr) for attr in attributes]

    async def get_by_experience(self, experience: str) -> list[AttributeSchema]:
        log.info("Getting attributes by experience", experience=experience)
        attributes = await self.repository.get_by_experience(experience)
        return [AttributeSchema.model_validate(attr) for attr in attributes]

    async def get_by_work_format(self, work_format: str) -> list[AttributeSchema]:
        log.info("Getting attributes by work format", work_format=work_format)
        attributes = await self.repository.get_by_work_format(work_format)
        return [AttributeSchema.model_validate(attr) for attr in attributes]

    async def count(self) -> int:
        return await self.repository.count()

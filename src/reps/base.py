from typing import Generic, Type, TypeVar

from tortoise.models import Model
from tortoise.queryset import QuerySet

ModelType = TypeVar("ModelType", bound=Model)


class BaseRepository(Generic[ModelType]):
    def __init__(self, model: Type[ModelType]):
        self.model = model

    def get_query(self) -> QuerySet[ModelType]:
        return self.model.all()

    async def get_by_id(self, id: int) -> ModelType | None:
        return await self.model.filter(id=id).first()

    async def get_all(
        self, limit: int | None = None, offset: int = 0
    ) -> list[ModelType]:
        query = self.get_query()
        if limit:
            query = query.limit(limit)
        if offset:
            query = query.offset(offset)
        return await query

    async def create(self, **data) -> ModelType:
        instance = await self.model.create(**data)
        return instance

    async def update(self, id: int, **data) -> ModelType | None:
        instance = await self.get_by_id(id)
        if not instance:
            return None
        await instance.update_from_dict(data).save()
        return instance

    async def delete(self, id: int) -> bool:
        instance = await self.get_by_id(id)
        if not instance:
            return False
        await instance.delete()
        return True

    async def exists(self, id: int) -> bool:
        return await self.model.filter(id=id).exists()

    async def count(self) -> int:
        return await self.get_query().count()

import uuid
from collections.abc import Sequence
from typing import Literal, overload

from src.core.repository.core import ModelType, RepositoryCore


class BaseRepository(RepositoryCore[ModelType]):
    async def create(
        self,
        create_data: dict
    ) -> ModelType:
        return await super()._create(
            create_data
        )

    async def batch_create(
        self,
        create_data_list: list[dict]
    ) -> Sequence[ModelType]:
        return await super()._batch_create(
            create_data_list
        )

    async def get_one_by(
        self,
        unique: bool = False,
        *load_options,
        **fields
    ) -> ModelType | None:
        return await super()._get_one_by(
            unique,
            *load_options,
            **fields
        )

    async def get_all_by(
        self,
        unique: bool = False,
        *load_options,
        **fields
    ) -> Sequence[ModelType]:
        return await super()._get_all_by(
            unique,
            *load_options,
            **fields
        )

    async def get_by_many_ids(
        self,
        ids: list[uuid.UUID],
        unique: bool = False,
        *load_options,
        **fields
    ) -> Sequence[ModelType]:
        return await super()._get_by_many_ids(
            ids,
            unique,
            *load_options,
            **fields
        )

    async def get_or_create(
        self,
        unique: bool = True,
        *load_options,
        **fields
    ) -> ModelType:
        return await super()._get_or_create(
            unique,
            *load_options,
            **fields
        )

    async def exists_by(
        self,
        **filters
    ) -> bool:
        return await super()._exists_by(
            **filters
        )

    @overload
    async def update(
        self,
        model_id: uuid.UUID,
        update_data: dict,
        raise_if_not_found: Literal[True],
        **filters
    ) -> ModelType: ...

    @overload
    async def update(
        self,
        model_id: uuid.UUID,
        update_data: dict,
        raise_if_not_found: Literal[False] = False,
        **filters
    ) -> ModelType | None: ...

    async def update(
        self,
        model_id: uuid.UUID,
        update_data: dict,
        raise_if_not_found: bool = False,
        **filters
    ) -> ModelType | None:
        return await super()._update(
            model_id,
            update_data,
            raise_if_not_found,
            **filters
        )

    async def batch_update(
        self,
        values_by_id: dict[uuid.UUID, dict],
        **filters
    ) -> Sequence[ModelType]:
        return await super()._batch_update(
            values_by_id,
            **filters
        )

    async def delete(
        self,
        model_id: uuid.UUID,
        raise_if_not_found: bool = False,
        **fields
    ) -> ModelType | None:
        return await super()._delete(
            model_id,
            raise_if_not_found,
            **fields
        )

    async def batch_delete(
        self,
        model_ids: list[uuid.UUID],
        raise_if_not_found: bool = False,
        **fields
    ) -> Sequence[ModelType]:
        return await super()._batch_delete(
            model_ids,
            raise_if_not_found,
            **fields
        )

import uuid
from collections.abc import Sequence
from typing import Literal, overload

from src.core.repository.core import ModelType, RepositoryCore


class UserScopedRepository(RepositoryCore[ModelType]):
    async def create(self, create_data: dict, user_id: uuid.UUID) -> ModelType:
        data_with_user = {**create_data, "user_id": user_id}
        return await super()._create(data_with_user)

    async def batch_create(
        self,
        create_data_list: list[dict],
        user_id: uuid.UUID
    ) -> Sequence[ModelType]:
        data_with_user = [
            {**create_data, "user_id": user_id}
            for create_data in create_data_list
        ]
        return await super()._batch_create(data_with_user)

    async def get_one_by(
        self,
        user_id: uuid.UUID,
        unique: bool = False,
        *load_options,
        **fields
    ) -> ModelType | None:
        fields["user_id"] = user_id
        return await super()._get_one_by(unique, *load_options, **fields)

    async def get_all_by(
        self,
        user_id: uuid.UUID,
        unique: bool = False,
        *load_options,
        **fields
    ) -> Sequence[ModelType]:
        fields["user_id"] = user_id
        return await super()._get_all_by(unique, *load_options, **fields)

    async def get_by_many_ids(
        self,
        user_id: uuid.UUID,
        ids: list[uuid.UUID],
        unique: bool = False,
        *load_options,
        **fields
    ) -> Sequence[ModelType]:
        fields["user_id"] = user_id
        return await super()._get_by_many_ids(ids, unique, *load_options, **fields)

    async def get_or_create(
        self,
        user_id: uuid.UUID,
        unique: bool = True,
        *load_options,
        **fields
    ) -> ModelType:
        fields["user_id"] = user_id
        return await super()._get_or_create(unique, *load_options, **fields)

    async def exists_by(
        self,
        user_id: uuid.UUID,
        **filters
    ) -> bool:
        filters["user_id"] = user_id
        return await super()._exists_by(**filters)

    @overload
    async def update(
        self,
        model_id: uuid.UUID,
        update_data: dict,
        user_id: uuid.UUID,
        raise_if_not_found: Literal[True],
        **filters
    ) -> ModelType: ...

    @overload
    async def update(
        self,
        model_id: uuid.UUID,
        update_data: dict,
        user_id: uuid.UUID,
        raise_if_not_found: Literal[False] = False,
        **filters
    ) -> ModelType | None: ...

    async def update(
        self,
        model_id: uuid.UUID,
        update_data: dict,
        user_id: uuid.UUID,
        raise_if_not_found: bool = False,
        **filters
    ) -> ModelType | None:
        if "user_id" in update_data:
            raise ValueError("Cannot update user_id")

        filters["user_id"] = user_id
        return await super()._update(
            model_id,
            update_data,
            raise_if_not_found,
            **filters
        )

    async def batch_update(
        self,
        values_by_id: dict[uuid.UUID, dict],
        user_id: uuid.UUID,
        **filters
    ) -> Sequence[ModelType]:
        if any("user_id" in values for values in values_by_id.values()):
            raise ValueError("Cannot update user_id")

        filters["user_id"] = user_id
        return await super()._batch_update(values_by_id, **filters)

    async def delete(
        self,
        model_id: uuid.UUID,
        user_id: uuid.UUID,
        raise_if_not_found: bool = False,
        **fields
    ) -> ModelType | None:
        fields["user_id"] = user_id
        return await super()._delete(model_id, raise_if_not_found, **fields)

    async def batch_delete(
        self,
        model_ids: list[uuid.UUID],
        user_id: uuid.UUID,
        raise_if_not_found: bool = False,
        **fields
    ) -> Sequence[ModelType]:
        fields["user_id"] = user_id
        return await super()._batch_delete(model_ids, raise_if_not_found, **fields)

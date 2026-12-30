import uuid
from decimal import Decimal

from src.accounts.exceptions import AccountNotFoundError
from src.accounts.models import Account
from src.accounts.repository import AccountRepository
from src.accounts.schemas import (
    AccountCheckResponse, AccountCreate, AccountRead, AccountUpdate
)
from src.categories.user_categories.repository import UserCategoryRepository
from src.common.enums import OperationType
from src.core.uow import IUnitOfWork
from src.operations.models import Operation
from src.operations.repository import OperationRepository


class AccountService:
    def __init__(self, uow: IUnitOfWork):
        self.uow = uow

    @property
    def acc_repo(self) -> AccountRepository:
        return self.uow.get_repo(AccountRepository)

    @property
    def cat_repo(self) -> UserCategoryRepository:
        return self.uow.get_repo(UserCategoryRepository)

    @property
    def op_repo(self) -> OperationRepository:
        return self.uow.get_repo(OperationRepository)

    async def _get_correction_category(
        self,
        amount: Decimal,
        user_id: uuid.UUID
    ):
        if amount > 0:
            return await self.cat_repo.get_or_create(
                user_id=user_id,
                name="__balance_correction__",
                type=OperationType.INCOME
            )
        return await self.cat_repo.get_or_create(
                user_id=user_id,
                name="__balance_correction__",
                type=OperationType.EXPENSE
            )

    async def create(
        self,
        create_data: AccountCreate,
        user_id: uuid.UUID
    ) -> tuple[Account, Operation | None]:
        data_dict = create_data.model_dump(exclude_unset=True)

        account = await self.acc_repo.create(
            create_data=data_dict,
            user_id=user_id
        )

        if not create_data.balance:
            return account, None

        await self.uow.flush()

        category = await self._get_correction_category(
            amount=create_data.balance,
            user_id=user_id
        )

        operation = await self.op_repo.create(
            {
                "amount": create_data.balance,
                "description": "Начальная корректировка счета",
                "account_id": account.id,
                "category_id": category.id
            },
            user_id=user_id
        )

        operation.category = category
        operation.account = account

        return account, operation

    async def check_account_status(
        self,
        create_data: AccountCreate,
        user_id: uuid.UUID
    ) -> AccountCheckResponse:
        accounts = await self.acc_repo.get_all_by(
            user_id=user_id,
            **create_data.model_dump(exclude={"balance"})
        )

        if not accounts:
            return AccountCheckResponse(status="free")

        active_account = next((acc for acc in accounts if acc.is_active), None)

        if active_account:
            return AccountCheckResponse(
                status="active_exists",
                active_account=AccountRead.model_validate(active_account)
            )

        return AccountCheckResponse(
            status="archived_exists",
            archived_accounts=[
                AccountRead.model_validate(acc) for acc in accounts
            ]
        )

    async def restore(
        self,
        account_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> Account:
        return await self.acc_repo.update(
            model_id=account_id,
            update_data={
                'is_active': True
            },
            user_id=user_id,
            raise_if_not_found=True
        )

    async def get_all(
        self,
        user_id: uuid.UUID,
        is_active: bool = True
    ) -> list[Account]:
        return list(
            await self.acc_repo.get_all_by(
                user_id=user_id,
                is_active=is_active
            )
        )

    async def update(
        self,
        account_id: uuid.UUID,
        update_data: AccountUpdate,
        user_id: uuid.UUID
    ) -> tuple[Account, Operation | None]:
        update_dict = update_data.model_dump(exclude_unset=True)

        account = await self.acc_repo.get_one_by(
            id=account_id,
            user_id=user_id
        )

        if not account:
            raise AccountNotFoundError()

        if not update_dict:
            return account, None

        operation = None

        if update_data.balance is not None:
            delta = update_data.balance - account.balance

            if delta != 0:
                category = await self._get_correction_category(delta, user_id)

                operation = await self.op_repo.create(
                    {
                        "amount": delta,
                        "description": "Корректировка счета",
                        "account_id": account.id,
                        "category_id": category.id
                    },
                    user_id=user_id
                )

                operation.category = category
                operation.account = account

        return await self.acc_repo.update(
            model_id=account_id,
            update_data=update_dict,
            user_id=user_id,
            raise_if_not_found=True
        ), operation

    async def soft_delete(
        self,
        account_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> Account:
        return await self.acc_repo.update(
            model_id=account_id,
            update_data={
                "is_active": False
            },
            user_id=user_id,
            raise_if_not_found=True
        )

    async def delete(
        self,
        account_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> bool:
        operations_exists = await self.op_repo.exists_by(
            user_id=user_id,
            account_id=account_id
        )

        if not operations_exists:
            await self.acc_repo.delete(
                model_id=account_id,
                user_id=user_id
            )
            return True

        await self.soft_delete(
            account_id=account_id,
            user_id=user_id
        )
        return False

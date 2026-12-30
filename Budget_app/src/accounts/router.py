import uuid

from fastapi import APIRouter, Query, Response

from src.accounts.dependencies import AccountServiceDep
from src.accounts.schemas import (
    AccountCheckResponse, AccountCreate, AccountMutationRead, AccountRead, 
    AccountUpdate
)
from src.auth.dependencies import CurrentUserID

router = APIRouter()

@router.post("/check_before_mutation", response_model=AccountCheckResponse)
async def check_before_mutation(
    account: AccountCreate,
    service: AccountServiceDep,
    user_id: CurrentUserID
):
    return await service.check_account_status(
        create_data=account,
        user_id=user_id
    )

@router.patch("/restore/{account_id}", response_model=AccountRead)
async def restore_account(
    account_id: uuid.UUID,
    service: AccountServiceDep,
    user_id: CurrentUserID
):
    return await service.restore(account_id, user_id)

@router.post("/", response_model=AccountMutationRead)
async def create_account(
    account: AccountCreate,
    service: AccountServiceDep,
    user_id: CurrentUserID
):
    created_account, operation = await service.create(account, user_id)

    return AccountMutationRead.model_validate(
        {**created_account.__dict__, "operation": operation}
    )

@router.get("/", response_model=list[AccountRead])
async def get_accounts(
    service: AccountServiceDep,
    user_id: CurrentUserID,
    active: bool = Query(...)
):
    return await service.get_all(user_id, is_active=active)

@router.patch("/{account_id}", response_model=AccountMutationRead)
async def update_account(
    account_id: uuid.UUID,
    account_update: AccountUpdate,
    service: AccountServiceDep,
    user_id: CurrentUserID
):
    updated_account, operation = await service.update(account_id, account_update, user_id)

    return AccountMutationRead.model_validate(
        {**updated_account.__dict__, "operation": operation}
    )

@router.delete("/{account_id}")
async def delete_account(
    account_id: uuid.UUID,
    service: AccountServiceDep,
    user_id: CurrentUserID
):
    deleted = await service.delete(account_id, user_id)

    if deleted:
        return Response(status_code=204)
    return Response(status_code=200)

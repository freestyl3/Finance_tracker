import uuid
from decimal import Decimal
from typing import TYPE_CHECKING, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.accounts.models import AccountType, Currency

if TYPE_CHECKING:
    from src.operations.schemas import OperationRead

class AccountRead(BaseModel):
    id: uuid.UUID
    name: str
    type: AccountType
    currency: Currency
    balance: Decimal = Field(examples=[10500.50])
    is_active: bool

    model_config = ConfigDict(from_attributes=True)

    @field_validator("balance", mode="after")
    @classmethod
    def quantize_balance(cls, v: Decimal) -> Decimal:
        return v.quantize(Decimal("0.01"))

class AccountMutationRead(AccountRead):
    operation: "OperationRead | None" = None

from src.operations.schemas import OperationRead

AccountMutationRead.model_rebuild()

class AccountCreate(BaseModel):
    name: str = Field(max_length=255, description="Название счета")
    balance: Decimal | None = Field(
        validation_alias="start_balance",
        default=Decimal("0.00")
    )
    type: AccountType = Field(description="Тип счета")
    currency: Currency = Field(description="Валюта счета")

class AccountUpdate(BaseModel):
    name: str | None = Field(None, max_length=255, description="Новое название счета")
    balance: Decimal | None = Field(None, description="Значение баланса для корректировки")

class AccountCheckResponse(BaseModel):
    status: Literal["free", "active_exists", "archived_exists"]
    active_account: AccountRead | None = None
    archived_accounts: list[AccountRead] | None = None

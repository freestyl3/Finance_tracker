import uuid
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import Column, ForeignKey, Index, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.common.enums import AccountType, Currency
from src.database.base import Base

if TYPE_CHECKING:
    from src.auth.models import User
    from src.operations.models import Operation

class Account(Base):
    name: Mapped[str] = mapped_column(String(255))
    type: Mapped[AccountType] = mapped_column()
    currency: Mapped[Currency] = mapped_column()
    balance: Mapped[Decimal] = mapped_column(
        Numeric(precision=15, scale=2),
        server_default="0"
    )
    is_active: Mapped[bool] = mapped_column(server_default="true")

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE")
    )

    user: Mapped["User"] = relationship("User", back_populates="accounts")
    operations: Mapped[list["Operation"]] = relationship(
        back_populates="account"
    )

    __table_args__ = (
        Index(
            "uq_active_accounts_name_type_curr", 
            "user_id", "name", "type", "currency", 
            unique=True, 
            postgresql_where=Column("is_active") == True
        ),
        Index("idx_user_is_active", "user_id", "is_active"),
    )

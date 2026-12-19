from datetime import datetime


from sqlalchemy import String, ForeignKey, DateTime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from User import User

class Base (DeclarativeBase):
    pass

class Plan(Base):
    __tablename__ = "plan"

    id:Mapped[int] = mapped_column(primary_key=True,autoincrement=True)
    content:Mapped[str] = mapped_column(String(300))
    begin_at: Mapped[datetime | None] = mapped_column(DateTime)
    deadline_at: Mapped[datetime | None] = mapped_column(DateTime)
    remark:Mapped[str|None] = mapped_column(String(60))
    status:Mapped[str|None] = mapped_column(String(20))
    update_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, nullable=False)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("user.id", ondelete="CASCADE"),  # 级联删除写这里！
        nullable=False
    )
    user: Mapped["User"] = relationship(back_populates="plans")

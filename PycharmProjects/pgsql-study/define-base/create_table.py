#定义模块
from sqlalchemy import String, ForeignKey, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker
from typing import List, Optional


class Base(DeclarativeBase):
    pass


#定义user具体模型对应具体的一张表
class User(Base):
    __tablename__ = "user_account"  # 表名（必须）
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(30))  #这个是非空且大小为30字符
    full_name: Mapped[Optional[str]]  #表示：fullname 列可以为 NULL,不加就默认非空
    #List['表名']表示一对多的关系，一个User对应多个address,查询的时候会自动多表查询，不用手动写join，
    #查询的时候把他当作属性值，直接用就可以了
    #这种关联只是查询的时候会自动使用join,而外键会自动检查对应的关系
    addresses: Mapped[List['Address']] = relationship(back_populates="user", cascade="all, delete-orphan")
#cascade="all, delete-orphan"，这个是当orm层面的级联删除，当删除user时会自动删除这个address,
    def __repr__(self) -> str:#这个方法是当打印一个对象（对应一条数据），会打印的出来的东西，不然就是地址
        return f"User(id={self.id!r}, name={self.name!r}, fullname={self.full_name!r})"


class Address(Base):
    __tablename__ = 'address'
    id: Mapped[int] = mapped_column(primary_key=True)
    email_address: Mapped[str]
    user_id: Mapped[int] = mapped_column(ForeignKey("user_account.id"))  #外键
    #反向关联
    user: Mapped["User"] = relationship(back_populates="addresses")
    def __repr__(self) -> str:
        return f"Address(id={self.id!r}, email_address={self.email_address!r})"

if __name__ == '__main__':
    #创建一个引擎：
    DATABASE_URL = "postgresql+psycopg2://kangzeran@localhost:5432/user_address"

    engine = create_engine(DATABASE_URL,echo=True)

    Base.metadata.create_all(engine)#在数据库中创建刚才写的所有的表
    #获取会话：方式一：直接Session(engine)   方式二：session工厂

    sessionFactory = sessionmaker(bind=engine)
    with sessionFactory() as session:
        spongebob = User(
            name="spongebob",
            full_name="Spongebob Squarepants",
            addresses=[Address(email_address="spongebob@sqlalchemy.org")],
        )
        sandy = User(
            name="sandy",
            full_name="Sandy Cheeks",
            addresses=[
                Address(email_address="sandy@sqlalchemy.org"),
                Address(email_address="sandy@squirrelpower.org"),
            ],
        )
        patrick = User(name="patrick", full_name="Patrick Star")
        session.add_all([spongebob, sandy, patrick])
        session.commit()




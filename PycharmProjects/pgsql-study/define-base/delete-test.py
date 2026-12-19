#删除操作
from sqlalchemy import select

from session_tool import sessionFactory
from create_table import User, Address
with sessionFactory() as session:
    sandy = session.get(User,20)#根据主键查询的专业方法
    #session.flush()把当前的修改类的操作都执行一遍，但不是提交事务，仍然可以回滚
    stmt = (
        select(Address)
        .join(Address.user)  # 需要联合查询主表是Address,联合的是user
        .where(User.name == 'sandy')
        .where(Address.email_address == "sandy_cheeks@sqlalchemy.org"))
    sandy_address = session.scalars(stmt).one()
    sandy.addresses.remove(sandy_address)
    stmt = select(User).where(User.name == 'patrick')
    patrick = session.scalars(stmt).one()
    session.delete(patrick)#alchemy会根据patrick这个对象的类型找到这个对应的表进行操作
    #而且这个操作会级联到另一张表这个是主表，那么如果删除了这个用户就会删除另一张表中对应的数据
#addresses: Mapped[List['Address']] = relationship(back_populates="user", cascade="all, delete-orphan")
    session.commit()






















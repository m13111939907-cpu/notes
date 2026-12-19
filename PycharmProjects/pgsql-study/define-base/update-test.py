from sqlalchemy import create_engine,select
from sqlalchemy.orm import sessionmaker
from create_table import User,Address
DATABASE_URL = 'postgresql+psycopg2://kangzeran:070611@localhost:5432/user_address'
engine = create_engine(DATABASE_URL,echo=True)
sessionFactory = sessionmaker(engine)
with (sessionFactory() as session):
    stmt = select(User).where(User.name == 'patrick')
    patrick = session.scalars(stmt).one()
    print(f'patrick的信息为{patrick}')
    #这个增加patrick的邮箱地址，这个就是根据模型的字段的类型具体添加
    patrick.addresses.append(Address(email_address="patrickstar@sqlalchemy.org"))
    #更改的已经存在的字段，就是直接赋值覆盖
    stmt = (
    select(Address)
    .join(Address.user)#需要联合查询主表是Address,联合的是user
    .where(User.name == 'sandy')
    .where(Address.email_address == "sandy@sqlalchemy.org"))
    sandy_address = session.scalars(stmt).one()
    sandy_address.email_address = 'sandy_cheeks@sqlalchemy.org'
    session.commit()



















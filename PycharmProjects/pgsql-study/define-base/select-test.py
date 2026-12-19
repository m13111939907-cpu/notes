import time

from sqlalchemy import select, create_engine
from sqlalchemy.orm import sessionmaker

from create_table import User, Address


if __name__=='__main__':
    start = time.time()
    DATA_URL = 'postgresql+psycopg2://kangzeran:070611@localhost:5432/user_address'
    engine = create_engine(DATA_URL,echo=True)
    sessionFactory = sessionmaker(bind=engine)
    with sessionFactory() as session:
        stmt =select(User)
        for user in session.scalars(stmt):
            print(f'{user.name} : {user.addresses}')
    end = time.time()
    print(end - start)


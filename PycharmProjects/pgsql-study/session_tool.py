from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

DATABASE_URL = 'postgresql+psycopg2://kangzeran:070611@localhost:5432/user_address'
engine = create_engine(DATABASE_URL,echo=True)
sessionFactory = sessionmaker(engine)

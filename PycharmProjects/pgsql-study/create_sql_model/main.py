from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import String
from typing import List

#创建模型：
#注意：sql模型和fastapi模型的区别，fastapi的模型是一个可以接收参数的对象，sql是可以进行操作数据库操作，可以加数据库的约束

class Base(DeclarativeBase):
    pass


class Student(Base):
    '''
    这里先写表名，再写数据库字段名
    '''
    __tablename__ = 'student'
    #Mapped[]是写该字段的类型,mapped_column是写有什么约束的
    id:Mapped[int] = mapped_column(primary_key=True)
    student_name:Mapped[str] = mapped_column(String(15))
    student_age:Mapped[int] = mapped_column()
    #后面可以写对象，表示跟其他的表有对应的关系，常见的是一对多

    grades:Mapped[List['Grade']] = relationship(back_populates='students',cascade='all,delete-orphan')

class Grade:
    id:Mapped[int] = mapped_column(primary_key=True)
    subject_name:Mapped[str] = mapped_column(String(20))
    score = Mapped[float|int] = mapped_column(index=True)
    students:Mapped[List['Student']] = relationship(back_populates='grades')






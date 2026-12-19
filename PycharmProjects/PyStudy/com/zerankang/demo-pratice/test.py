#装饰器

class Person:
    def __init__(self,name,gender,age):
        self.name = name
        self.gender = gender
        self.age = age



def outer(func):
    def inner():
        print('这个是增强的逻辑')
        return func()
    return inner

@outer
def say_hello():
    print('你好')


res = say_hello()

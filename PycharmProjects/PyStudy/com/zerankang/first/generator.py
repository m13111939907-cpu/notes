#region
# def get_generator():
#     print('生成器开始执行了。。。')
#     print('要开始暂停了。。。')
#     yield 999
#     a = 200
#     print('开始运行了...')
#     yield
#     a = 100
#     print('第二次暂停....')
#     return a
#
# generator = get_generator()#得到的是生成器的对象
# print(generator)
# a = next(generator)
# print('本次暂停的返回值是：',a)
# next(generator)
# try:
#     next(generator)
# except Exception as e :
#     print(e)#会直接作为异常信息直接输出这个返回值
# print('生成器函数运行结束了')
#运行生成器，并得到返回值
#endregion
from scipy.constants import year


#region
# nums = [1,34,556,67,5,6]
# def get_generator(l):
#     yield from l
# g = get_generator(nums)
# for item in g:
#     print(item)
#endregion

# region
# class Peron:
#
#     def __init__(self,name,age,sex):
#         self.name = name
#         self.age = age
#         self.sex = sex
#     def __iter__(self):
#         yield self.name
#         yield self.age
#         yield self.sex
##有yield的函数不会执行而是返回一个生成器对象，正好符合迭代器的条件
##然后这个yield还会作为每次next的返回值，也是刚刚好
#
# p = Peron('zhangsan',18,'男')
# for item in p :
#     print(item)
# endregion

#fo_bo:(推荐写法)用来处理遍历的逻辑
#region
def fo_bo(total):
    pre = cur = 1
    for index in range(total):
        if  total<=2:
            yield 1
        else :
            value = pre + cur
            pre = cur
            cur = value
            yield value

res = fo_bo(10)
for item in res :
    print(item)
#endregion



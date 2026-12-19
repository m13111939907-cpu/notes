#region
# #手写迭代器
# class Iter:
# #用初始化属性index作为指针，访问当前位置的元素：
#     def __init__(self,l):
#         self.index = 0
#         self.l = list(l)
#
#     def __iter__(self):
#         return self
#     def __next__(self):
#         if self.index>=len(self.l):
#             raise StopIteration
#         print('这是我增加的逻辑....')
#         value = self.l[self.index]
#         self.index +=1
#         return value
# p = (1,2,3,4,5,6)
# it = Iter(p)
# for item in it :
#     print(item)
#其实还可以手写遍历对象中的每一个属性，这就是手写的好处
#endregion

#map函数测试，in 是判断是否在这个序列中有这个元素
#endregion
nums = [1,2,3,4,6,7]
l1  = map(lambda n:n*2 if n>=2 and n<=6 else n,nums)
for item in l1:
    print(item)
#filter函数测试，
l2  = filter(lambda n:n if n>=2 and n<=6 else n,nums)
print(type(l2))
for item in l2:
    print(item)

#手写迭代器：得到一个迭代器对象之后可以直接遍历
class Person:
    def __init__(self,*args):
        self.l = list(args)
        self.index = 0
    def __iter__(self):
        return self
    def __next__(self):
        if self.index<len(self.l):
            print('在这里增加逻辑.....')
            value = self.l[self.index]
        else:
            raise StopIteration
        self.index +=1
        return value

p1 = Person('zhangsan',1,3,4,5,6)
for item in p1 :
    print(item)





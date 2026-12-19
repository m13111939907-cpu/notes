#lambda表达式
def get_pro_fun(f):
    a = 1
    print('before')
    f()
    print('after')
get_pro_fun(lambda :print('this function is running'))#注意lambda只允许写一行
#后面的表达式可以写条件表达式
get_pro_fun(lambda :print('this is true') if True else print('this is false') )
#map,和filter函数就是传入的是操作的函数，可用lambda
nums = [1,2,3,4,5,6,7,8,9,0]
# l = map(lambda n:n*2,nums)
# for item in l :
#     print(item)
#列表推导式相当于map和filter
p = [item*2 for item in nums if item>4 ]
for index,item in enumerate(p) :
    print(index,item,sep='-',end=' ')#print的高级使用
a = 1
b = 2
print(b/a)#一定是浮点数
#想要整数的话用//
if isinstance(a,int) :
    print("是整数")
else: print("不是")
def funa(a, b, *args):
    '''
    这集神了
    :param a:
    :param b:
    :param args:
    :return:
    '''
    return a+b+sum(args)
num = funa(1,2,3,4,5,6)
print(num)
def func (a, b, **kwargs):
    return a+b+sum(kwargs.values())
num1 = func(1,2,c = 3,f = 4)
print(num1)
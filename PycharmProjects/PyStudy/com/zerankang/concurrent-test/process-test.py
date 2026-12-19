# region
# #进程的创建：
# # import os
# # import time
# #
# # from multiprocessing import Process
# # def say_hello():
# #     print(f'{os.getpid()}线程在打印{1}')
# #     time.sleep(1)
# #     print(f'{os.getpid()}线程在打印{2}')
# #     time.sleep(1)
# #     print(f'{os.getpid()}线程在打印{3}')
# #     time.sleep(1)
# #     print(f'{os.getpid()}线程在打印{4}')
# #     time.sleep(1)
# #     print(f'{os.getpid()}线程在打印{5}')
# #     time.sleep(1)
# #
# #
# #
# #
# #
# #
# # if __name__ == "__main__":
# #     p1 = Process(target=say_hello)
# #     p2 = Process(target=say_hello)
# #     p3 = Process(target=say_hello)
# #     p4 = Process(target=say_hello)
# #     p5 = Process(target=say_hello)
# #     p1.start()
# #     p2.start()
# #     p3.start()
# #     p4.start()
# #     p5.start()
#
#
# #锁：
# from multiprocessing import Lock, Process,set_start_method   #也可以用这个RLock,防止这个嵌套的锁
# import time
# import os
#
# # 创建全局锁对象
# lock = None
#
#
# def say_hello(lock):
#     for i in range(7):
#         with lock:
#             print(f'{os.getpid()}进程在打印{i}')
#             time.sleep(1)
#
#
# if __name__ == "__main__":
#     set_start_method('fork')#fork模式会更好一点比spawn好一点
#     lock = Lock()
#     p1 = Process(target=say_hello,args=(lock,))
#     p2 = Process(target=say_hello,args=(lock,))
#     p3 = Process(target=say_hello,args=(lock,))
#     p4 = Process(target=say_hello,args=(lock,))
#     p5 = Process(target=say_hello,args=(lock,))
#
#     # 启动进程前不需要调用init_lock，直接在main中创建Lock即可
#     #macOS创建进程的时候是spawn模式，子进程创建好了，不会立刻获得这个锁，
#     #而是根据主进程给的信息去找到这个锁，但是主进程跑完了要回收这个锁，回收了之后但是子进程还在用这个已经回收的锁，
#     #所以就会抛出异常，回收资源不可以再用，
#     p1.start()
#     p2.start()
#     p3.start()
#     p4.start()
#     p5.start()
    # p1.join()
    # p2.join()
    # p3.join()
    # p4.join()
    # p5.join()
#
#
#
# endregion
import os
from datetime import time
#join阻塞当前的线程：
#terminate强制终止一个进程，但是不会立刻执行

#region
# from multiprocessing import Lock, Process   #也可以用这个RLock,防止这个嵌套的锁
# import time
# import os
# from multiprocessing import RLock,set_start_method
#
#
# #创建一个守护进程：
# def daemon_test():
#     for index in range(5):
#         print(f'{os.getpid()}守护进程正在工作第{index}次')
#         time.sleep(1)
#
# def say_hello(lock):
#     for i in range(7):
#         with lock:
#             print(f'{os.getpid()}进程在打印{i}')
#             time.sleep(1)
#
# if __name__ == '__main__':
#     set_start_method("fork")
#     lock = RLock()
#     d1 = Process(target=say_hello,args=(lock,), daemon=True)
#     d1.start()
#     d1.join()
#     print('守护进程结束了')

#endregion


# region
# #生产者消费者模式：
# #队列：进程之间传递信息，先进后出Queue,本质是可以跨进程共享的
# from multiprocessing import Queue,Process,set_start_method,RLock
# import time,os
# #queue是操作系统提供的，只有这个能实现共享
# def get_element(lock,qe):
#     while True:
#         e = qe.get()
#         with lock:
#             print(f'{os.getpid()}取出了{e}')
#         time.sleep(1)
#
# def input_element(lock,qe):
#     index = 4
#     while True:
#         with lock:
#             qe.put(f'第{index}个元素')
#             print(f'{os.getpid()}放入了第{index}个元素')
#         index+=1
#         time.sleep(1)
#
#
# if __name__ == '__main__':
#     set_start_method('fork')
#     lock = RLock()
#     qe = Queue(3)
#     # 如果队列满了 放元素会默认等待，等到有进程取出元素，put_nowait()会直接报错
#     qe.put('第1个元素')
#     qe.put('第2个元素')
#     qe.put('第3个元素')
#     p_get_element = Process(target=get_element,args=(lock,qe))
#     p_input_element = Process(target=input_element,args=(lock,qe))
#     p_get_element.start()
#     p_input_element.start()
#endregion


#region
#进程池：

# from  concurrent.futures import ProcessPoolExecutor,as_completed
# from multiprocessing import RLock,set_start_method,Manager
# import os
# def work(lock,index):
#     with lock:
#         print(f'{os.getpid()}进行工作{index}')
#     time.sleep(1)
#     return f'任务{index}已完成'
#
# if __name__ == '__main__':
#     set_start_method('fork')
#     lock = Manager().RLock()
#     with ProcessPoolExecutor(3) as executor:
#         index = 0
#         # for index in range(10):
#         #     future1 = executor.submit(work, lock,index)# 提交任务，返回值是一个future对象
#         #     l.append(future1)
#         # 可以通过.result()阻塞当前的进程得到返回值
# #用map批量提交：但是map只能按照提交的顺序输出,线程池的锁必须用Manager的RLock
#         l = executor.map(work,
#                      [lock] * 10,
#                      range(10))
#     for item in l :
#         print(item)
# endregion

#线程的使用与进程一样的，语法一样，区别：
'''
线程：共享同一个进程的内存
全局变量大家都能改，所以要加锁

进程：一个崩了，其他没事
线程：一个崩了，整个进程一起死

进程：不受 GIL 影响，可以多核并行
线程：受 GIL 限制，同一时间只能一个线程被 CPU 执行

计算密集（大量运算） → 多进程
IO 密集（网络、文件、数据库） → 多线程 / 异步
'''
#协程，协程函数用async修饰，不会执行，返回的是一个协程对象
import random,asyncio

async def io_work(lock,index):
    async with lock:
        print(f'io任务{index}执行,io操作执行')
        await asyncio.sleep(2)
        print('写入成功')
    await asyncio.sleep(1)

async def cpu_work(lock,index):
    async with lock:
        print(f'cpu任务{index}的结果为{random.randint(10,100)**3}')
        print(f'cpu任务{index+1}的结果为{random.randint(10,100)**3}')
        print(f'cpu任务{index+2}的结果为{random.randint(10,100)**3}')
        print(f'cpu任务{index+3}的结果为{random.randint(10,100)**3}')
        print(f'cpu任务{index+4}的结果为{random.randint(10,100)**3}')

if __name__ =='__main__':
    async def main():
        lock = asyncio.Lock()
        index_cpu = 0
        index_io = 0
        await asyncio.gather(cpu_work(lock,index_cpu),
                       io_work(lock,index_io))
        #或者asyncio.create_task(work())

    asyncio.run(main())#这个是启动事件循环









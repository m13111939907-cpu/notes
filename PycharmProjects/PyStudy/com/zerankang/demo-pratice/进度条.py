import time
time.sleep(1)
print('准备开始加载')
time.sleep(0.5)
for i in range(101):
    print(f'加载进度{i}%\r' ,end='',flush=True )
    time.sleep(0.1)
print('加载完毕')
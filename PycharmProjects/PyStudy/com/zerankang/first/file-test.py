with open('a.txt', 'at+')as f1:
    f1.write('你好啊，爻光')
    f1.seek(0, 0)
    res = f1.readline(3)
print(res)
#这是一个学生管理系统
from datetime import datetime

#父类
class Person:
    def __init__(self,name,age,gender):
        self.name = name
        self.age = age
        self.gender = gender

#学生类
class Student(Person):
    count = 0
    def __init__(self,name,age,gender):
        super().__init__(name,age,gender)
        Student.count+=1
        self.stu_id = f'{datetime.now().year}{Student.count:03d}'
        self.scores ={}
#添加成绩
    def add_score(self,subject,grade):
        self.scores[subject] =int(grade)
#算平均成绩
    def aver_core(self):
        if self.scores:
            aver = sum(self.scores.values())/len(self.scores)
            return aver
        else:
            return 0

    def __str__(self):
        return f'{self.name}-{self.age}-{self.gender},成绩：{self.scores},平均分：{self.aver_core():.1f}'




class Manager:

    def __init__(self):
        self.stu_list = list()

    def add_student(self):
        name = input('请输入姓名:')
        age = input('请输入年龄:')
        gender = input('请输入性别:')
        s = Student(name,age,gender)
        self.stu_list.append(s)
        print(f'添加成功，学号是：{s.stu_id}')

    def del_stu(self):
        id = input('请输入要删除学生的id:')
        for s in self.stu_list:
            if s.stu_id == id :
                self.stu_list.remove(s)
                print('删除成功')
                return
        print('删除失败，未找到该学生')

    def show_all_stu(self):
        if self.stu_list:
            for s in self.stu_list:
                print(s)
        else : print('当前无学生')

    def add_stu_socre(self):
        id = input('请输入学生的学号：')
        for s in self.stu_list:
            if(s.stu_id == id):
                score =input('请科目-成绩的形式输入，并用逗号隔开')
                sub_list = score.replace('，',',').split(',')
                for l in sub_list :
                    subject,grade = l.split('-')
                    s.add_score(subject,grade)

                print('添加成功：')
                return
        print('添加失败，未找到该学生')

    def run(self):
        while True:
            print('***********学生管理系统***********')
            print('1添加学生')
            print('2删除学生')
            print('3录入成绩')
            print('4查看所有学生')
            print('5退出')

            choice = input('请选择:')
            if choice == '1':
                self.add_student()
            elif choice == '2':
                self.del_stu()
            elif choice == '3':
                self.add_stu_socre()
            elif choice == '4':
                self.show_all_stu()
            elif choice =='5':
                break;
            else:print('输入有误')
        print('已退出，谢谢使用')

manage = Manager()
manage.run()
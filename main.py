import sqlite3

conn = sqlite3.connect("jobs.db")  # 打开（或新建）数据库文件
cur = conn.cursor()  # 游标，用来执行SQL语句
cur.execute(
    "CREATE TABLE IF NOT EXISTS applications (id INTEGER PRIMARY KEY, company TEXT, position TEXT, status TEXT, remarks TEXT)")


def add_application():
    company = input("公司名: ")
    position = input("职位: ")
    status = input("状态: ")
    remarks = input("备注: ")

    cur.execute("INSERT INTO applications (company, position, status, remarks) VALUES (?,?,?,?)", (company, position, status, remarks))
    conn.commit()  # 提交，不写这句数据不会真正保存

def show_all():
    cur.execute("SELECT * FROM applications")
    rows = cur.fetchall()               # 取出所有结果，是一个列表
    for i, row in enumerate(rows, 1):
        print(f"{i}. {row[1]} | {row[2]} | {row[3]} | {row[4]}")
    print()

while True:
    print("1. 添加记录  2. 查看记录  0. 退出")
    choice = input("请选择: ")
    if choice == "1":
        add_application()
    elif choice == "2":
        show_all()
    elif choice == "0":
        break
    else:
        print("输入的内容无效\n")
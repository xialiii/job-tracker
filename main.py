import sqlite3

conn = sqlite3.connect("jobs.db")  # 打开（或新建）数据库文件
cur = conn.cursor()  # 游标，用来执行SQL语句
cur.execute(
    "CREATE TABLE IF NOT EXISTS applications (id INTEGER PRIMARY KEY, company TEXT, position TEXT, status TEXT, remarks TEXT)")


def add_application():
    company = input("Company: ")
    position = input("Position: ")
    status = input("Status: ")
    remarks = input("Remarks: ")

    cur.execute("INSERT INTO applications (company, position, status, remarks) VALUES (?,?,?,?)", (company, position, status, remarks))
    conn.commit()  # 提交

def show_all():
    cur.execute("SELECT * FROM applications")
    rows = cur.fetchall()               # 取出所有结果，是一个列表
    for row in rows:
        print(f"{row[0]}. {row[1]} | {row[2]} | {row[3]} | {row[4]}")
    print()

def get_number(prompt):
    while True:
        try:
            n = int(input(prompt))
            return n
        except ValueError:
            print("Input is Not a number")

def delete_application():
    show_all()
    while True:
        num = get_number("No. to delete:  (Press 0 to return)\n")

        if num == 0:
            return
        cur.execute("SELECT id FROM applications WHERE id = ?", (num,))
        if cur.fetchone() is None:
            print(f"No. {num} not exist, please try again:  (Press 0 to return)\n")
        else:
            break
    cur.execute("DELETE FROM applications WHERE id = ?", (num,))
    conn.commit()
    print("Delete successful!\n")

def update_status():
    show_all()
    while True:
        num = get_number("No. to update:  (Press 0 to return)\n")
        if num == 0:
            return
        cur.execute("SELECT id FROM applications WHERE id = ?", (num,))
        if cur.fetchone() is None:
            print(f"No. {num} not exist, please try again:  (Press 0 to return)\n")
        else:
            break

    status_new = input("New status: ")
    cur.execute("UPDATE applications SET status = ? WHERE id = ?", (status_new, num))
    conn.commit()
    cur.execute("SELECT * FROM applications WHERE id = ?", (num,))
    row = cur.fetchone()
    print("Update successful!")
    print(f"{row[0]}. {row[1]} | {row[2]} | {row[3]} | {row[4]}\n")

while True:
    print("Please choose: 1. Add record  2. Show all records  3. Update record  4. Delete Record  0. Exit")
    choice = input("Please choose: \n")
    if choice == "1":
        add_application()
    elif choice == "2":
        show_all()
    elif choice == "3":
        update_status()
    elif choice == "4":
        delete_application()
    elif choice == "0":
        break
    else:
        print("Invalid input\n")
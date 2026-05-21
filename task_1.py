import sqlite3


def db_query(sql, params=(), fetch=False):
    with sqlite3.connect("students.db") as conn:
        res = conn.execute(sql, params)
        if fetch:
            return res.fetchall()
        conn.commit()


db_query("CREATE TABLE IF NOT EXISTS students (id INTEGER PRIMARY KEY, name TEXT, sur TEXT, patr TEXT, grp TEXT, grades TEXT)")

while True:
    print('\n' + '=' * 50)
    print("1.Добавить")
    print("2.Все")
    print("3.Один")
    print("4.Группа(ред)")
    print("5.Удалить")
    print("6.Балл группы")
    print("0.Выход")
    print('=' * 50 + '\n')

    cmd = input("Выбор: ")

    if cmd == '0':
        break

    elif cmd == '1':
        data = [input(f"{n}: ") for n in ["Имя", "Фамилия", "Отчество", "Группа"]]
        gs = [input(f"Оценка {i + 1}: ") for i in range(4)]
        db_query("INSERT INTO students (name, sur, patr, grp, grades) VALUES (?,?,?,?,?)", (*data, ",".join(gs)))

    elif cmd == '2':
        rows = db_query("SELECT * FROM students", fetch=True)
        if rows:
            for r in rows:
                print(f"ID:{r[0]} | {r[2]} {r[1]} | Группа: {r[4]}")
        else:
            print("Список студентов пуст")

    elif cmd == '3':
        r = db_query("SELECT * FROM students WHERE id=?", (input("ID: "),), True)
        if r:
            r = r[0]
            gs = [int(g) for g in r[5].split(',')]
            print(f"{r[2]} {r[1]} {r[3]} | Гр: {r[4]} | Ср.балл: {sum(gs) / len(gs):.2f}")
        else:
            print("Студент не найден")

    elif cmd == '4':
        sid = input("ID студента: ")
        grp = input("Новая группа: ")
        if grp:
            db_query("UPDATE students SET grp=? WHERE id=?", (grp, sid))
            print("Группа обновлена")

    elif cmd == '5':
        sid = input("ID для удаления: ")
        db_query("DELETE FROM students WHERE id=?", (sid,))
        print("Студент удален")

    elif cmd == '6':
        grp = input("Название группы: ")
        rows = db_query("SELECT grades FROM students WHERE grp=?", (grp,), True)
        if rows:
            all_g = [int(g) for r in rows for g in r[0].split(',')]
            if all_g:
                print(f"Средний балл группы {grp}: {sum(all_g) / len(all_g):.2f}")
            else:
                print("В группе нет оценок")
        else:
            print("Группа не найдена")
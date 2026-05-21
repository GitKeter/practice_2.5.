import requests
import sqlite3

DB_FILE = "groups.db"
CURRENCY_URL = "https://www.cbr-xml-daily.ru/daily_json.js"

currency_data = {}


def init_database():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS groups (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS group_currencies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            group_id INTEGER,
            currency_code TEXT NOT NULL,
            FOREIGN KEY (group_id) REFERENCES groups (id) ON DELETE CASCADE,
            UNIQUE(group_id, currency_code)
        )
    ''')

    conn.commit()
    conn.close()


def fetch_currency_data():
    global currency_data
    try:
        response = requests.get(CURRENCY_URL)
        response.raise_for_status()
        data = response.json()
        currency_data = data.get('Valute', {})
    except:
        currency_data = {}


def print_all_currencies():
    if not currency_data:
        return
    for code, info in sorted(currency_data.items()):
        name = info.get('Name', '')
        nominal = info.get('Nominal', 1)
        value = info.get('Value', 0)
        print(f"{code} {nominal} {name} {value}")


def print_currency_by_code():
    if not currency_data:
        return
    code = input("Введите код валюты: ").upper().strip()
    if code in currency_data:
        info = currency_data[code]
        print(f"{code}")
        print(f"{info.get('Name', '')}")
        print(f"{info.get('Nominal', 1)}")
        print(f"{info.get('Value', 0)}")
    else:
        print("Не найдено")


def get_group_id(group_name):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM groups WHERE name = ?", (group_name,))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else None


def create_group():
    group_name = input("Введите название группы: ").strip()
    if not group_name:
        return

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO groups (name) VALUES (?)", (group_name,))
        conn.commit()
        print(f"Группа '{group_name}' создана")
    except sqlite3.IntegrityError:
        print("Группа с таким названием уже существует")
    finally:
        conn.close()


def add_currency_to_group():
    if not currency_data:
        print("Нет данных о валютах")
        return

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM groups ORDER BY name")
    groups = cursor.fetchall()
    conn.close()

    if not groups:
        print("Нет созданных групп")
        return

    print("Существующие группы:")
    for group in groups:
        print(group[0])

    group_name = input("Введите название группы: ").strip()
    group_id = get_group_id(group_name)
    if not group_id:
        print("Группа не найдена")
        return

    code = input("Введите код валюты: ").upper().strip()
    if code not in currency_data:
        print("Валюта не найдена")
        return

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO group_currencies (group_id, currency_code) VALUES (?, ?)",
            (group_id, code)
        )
        conn.commit()
        print(f"Валюта {code} добавлена в группу {group_name}")
    except sqlite3.IntegrityError:
        print("Эта валюта уже есть в группе")
    finally:
        conn.close()


def remove_currency_from_group():
    group_name = input("Введите название группы: ").strip()
    group_id = get_group_id(group_name)
    if not group_id:
        print("Группа не найдена")
        return

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT currency_code FROM group_currencies WHERE group_id = ? ORDER BY currency_code",
        (group_id,)
    )
    currencies = cursor.fetchall()
    conn.close()

    if not currencies:
        print("В группе нет валют")
        return

    print("Валюты в группе:")
    for currency in currencies:
        print(currency[0])

    code_to_remove = input("Введите код валюты для удаления: ").upper().strip()

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM group_currencies WHERE group_id = ? AND currency_code = ?",
        (group_id, code_to_remove)
    )
    if cursor.rowcount > 0:
        conn.commit()
        print(f"Валюта {code_to_remove} удалена из группы")
    else:
        print("Валюта не найдена в группе")
    conn.close()


def list_groups():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("SELECT id, name FROM groups ORDER BY name")
    groups = cursor.fetchall()

    if not groups:
        print("Нет созданных групп")
        conn.close()
        return

    for group_id, group_name in groups:
        print(f"\n{group_name}")

        cursor.execute(
            "SELECT currency_code FROM group_currencies WHERE group_id = ? ORDER BY currency_code",
            (group_id,)
        )
        currencies = cursor.fetchall()

        if currencies:
            for currency in currencies:
                code = currency[0]
                if code in currency_data:
                    info = currency_data[code]
                    print(f"  {code} {info.get('Name', '')} {info.get('Value', 0)}")
                else:
                    print(f"  {code} (нет данных о курсе)")
        else:
            print("  пусто")

    conn.close()


def edit_group_menu():
    while True:
        print("\n1. Добавить валюту")
        print("2. Удалить валюту")
        print("0. Назад")
        choice = input("Выберите действие: ").strip()
        if choice == '1':
            add_currency_to_group()
        elif choice == '2':
            remove_currency_from_group()
        elif choice == '0':
            break


def main():
    init_database()

    fetch_currency_data()
    while True:
        print('\n' + '=' * 60)
        print("1. Все валюты")
        print("2. Поиск по коду")
        print("3. Создать группу")
        print("4. Все группы")
        print("5. Редактировать группы")
        print("6. Обновить курсы")
        print("0. Выход")
        print('=' * 60 + '\n' )
        choice = input("Выберите действие: ").strip()
        if choice == '1':
            print_all_currencies()
        elif choice == '2':
            print_currency_by_code()
        elif choice == '3':
            create_group()
        elif choice == '4':
            list_groups()
        elif choice == '5':
            edit_group_menu()
        elif choice == '6':
            fetch_currency_data()
            print("Курсы обновлены")
        elif choice == '0':
            break


if __name__ == "__main__":
    main()
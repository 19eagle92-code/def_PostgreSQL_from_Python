import psycopg2
from сlients import *

# Подключение к БД
my_pw = input("Введите ваш пароль:")
conn = psycopg2.connect(database="clients_db", user="postgres", password=my_pw)

with conn.cursor() as cur:
    # Очистка и создание таблиц
    cur.execute("DROP TABLE IF EXISTS client_phone_number")
    cur.execute("DROP TABLE IF EXISTS clients_info")
    create_tables(cur)

    # Примеры использования функций:

    # 1. Добавление клиентов
    new_client(cur, "Иван", "Иванов", "ivan@mail.ru", "123456789")
    new_client(cur, "Петр", "Петров", "petr@mail.ru")

    # 2. Добавление телефона
    add_phone(cur, 1, "987654321")

    # 3. Поиск клиента
    client = find_client(cur, name="Иван", surname="Иванов")
    print("Найден клиент:", client)

    # 4. Обновление данных
    update_client(cur, 1, email="new_ivan@mail.ru")

    # Коммит изменений
    conn.commit()

conn.close()

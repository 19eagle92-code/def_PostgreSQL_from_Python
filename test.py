import psycopg2


def create_tables(cursor):
    """Создает структуру БД (таблицы) для хранения информации о клиентах"""
    cursor.execute(
        """CREATE TABLE IF NOT EXISTS clients_info (
            id SERIAL PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            surname VARCHAR(255) NOT NULL,
            email VARCHAR(80) UNIQUE NOT NULL); """
    )

    cursor.execute(
        """CREATE TABLE IF NOT EXISTS client_phone_number (
            phone_number_id SERIAL PRIMARY KEY,
            client_id INTEGER NOT NULL REFERENCES clients_info(id) ON DELETE CASCADE,
            phone_number VARCHAR(20) NULL); """
    )


def new_client(cursor, name, surname, email, phone_number=None):
    """Функция добавления нового клиента"""
    cursor.execute(
        """INSERT INTO clients_info (name, surname, email) 
        VALUES (%s, %s, %s) RETURNING id;""",
        (name, surname, email),
    )
    client_id = cursor.fetchone()[0]

    if phone_number:
        cursor.execute(
            """INSERT INTO client_phone_number (client_id, phone_number) 
            VALUES (%s, %s);""",
            (client_id, phone_number),
        )


def add_phone(cursor, client_id, phone_number):
    """Добавить телефон для существующего клиента"""
    cursor.execute(
        "INSERT INTO client_phone_number (client_id, phone_number) VALUES (%s, %s)",
        (client_id, phone_number),
    )


def update_client(cursor, client_id, name=None, surname=None, email=None):
    """Изменить данные о клиенте"""
    if name:
        cursor.execute(
            "UPDATE clients_info SET name = %s WHERE id = %s", (name, client_id)
        )
    if surname:
        cursor.execute(
            "UPDATE clients_info SET surname = %s WHERE id = %s", (surname, client_id)
        )
    if email:
        cursor.execute(
            "UPDATE clients_info SET email = %s WHERE id = %s", (email, client_id)
        )


def delete_phone(cursor, client_id, phone_number=None):
    """Удалить телефон для существующего клиента"""
    if phone_number:
        cursor.execute(
            "DELETE FROM client_phone_number WHERE client_id = %s AND phone_number = %s",
            (client_id, phone_number),
        )
    else:
        cursor.execute(
            "DELETE FROM client_phone_number WHERE client_id = %s", (client_id,)
        )


def delete_client(cursor, client_id):
    """Удалить существующего клиента"""
    cursor.execute("DELETE FROM clients_info WHERE id=%s", (client_id,))


def find_client(cursor, name=None, surname=None, email=None, phone_number=None):
    """Найти клиента по его данным"""
    if phone_number:
        cursor.execute(
            """SELECT ci.id, ci.name, ci.surname, ci.email, cpn.phone_number 
            FROM clients_info ci
            JOIN client_phone_number cpn ON ci.id = cpn.client_id
            WHERE cpn.phone_number = %s""",
            (phone_number,),
        )
    elif email:
        cursor.execute(
            "SELECT id, name, surname, email FROM clients_info WHERE email = %s",
            (email,),
        )
    elif name and surname:
        cursor.execute(
            "SELECT id, name, surname, email FROM clients_info WHERE name = %s AND surname = %s",
            (name, surname),
        )
    else:
        return None

    return cursor.fetchall()


my_pw = input("Введите ваш пароль:")
conn = psycopg2.connect(database="clients_db", user="postgres", password=my_pw)

with conn.cursor() as cur:
    # Очистка и создание таблиц
    cur.execute("DROP TABLE IF EXISTS client_phone_number")
    cur.execute("DROP TABLE IF EXISTS clients_info")

    # Примеры использования функций:

    # 1. Создание таблиц
    create_tables(cur)

    # 2. Добавление клиентов
    new_client(cur, "Иван", "Иванов", "ivan@mail.ru", "123456789")
    new_client(cur, "Петр", "Петров", "petr@mail.ru")

    # 3. Добавление телефона для существующего клиента
    add_phone(cur, 1, "987654321")

    # 4. Обновление данных
    update_client(cur, 1, email="new_ivan@mail.ru")

    # 5. Удаление телефона для существующего клиента
    delete_phone(cur, 1, 12345678)

    # 6. Удалить существующего клиента
    delete_client(cur, 1)

    # 7. Поиск клиента
    client = find_client(cur, name="Иван", surname="Иванов")
    print("Найден клиент:", client)

    # Коммит изменений
    conn.commit()

conn.close()

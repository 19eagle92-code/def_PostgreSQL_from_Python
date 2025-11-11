from re import S
from sqlite3 import Cursor
from prometheus_client import s
import psycopg2


my_pw = "eagle12345678"
conn = psycopg2.connect(database="clients_db", user="postgres", password=my_pw)
with conn.cursor() as cur:
    cur.execute("DROP TABLE IF EXISTS client_phone_number ")
    cur.execute("DROP TABLE IF EXISTS clients_info ")

    def create_table(cursor):
        """Создает структуру БД (таблицы) для хранения информации о клиентах"""
        cursor.execute(
            """CREATE TABLE IF NOT EXISTS clients_info (
      id SERIAL PRIMARY KEY,
      name VARCHAR(255) NOT NULL,
      surname VARCHAR(255) NOT NULL,
      email VARCHAR(80) UNIQUE NOT NULL); """
        )

        cursor.execute(
            """ CREATE TABLE IF NOT EXISTS client_phone_number (
      phone_number_id SERIAL PRIMARY KEY,
      client_id INTEGER NOT NULL REFERENCES clients_info(id) ON DELETE CASCADE,
      phone_number VARCHAR(20) NULL); """
        )

    def new_client(cursor, name, surname, email, phone_number=None):
        """Функция добавления нового клиента"""
        # Добавляем клиента в основную таблицу
        cursor.execute(
            """INSERT INTO clients_info (name, surname, email) 
        VALUES (%s, %s, %s) RETURNING id;""",
            (name, surname, email),
        )

        # Получаем ID нового клиента
        client_id = cursor.fetchone()[0]

        # Добавляем телефон, если он указан
        if phone_number:
            cursor.execute(
                """INSERT INTO client_phone_number (client_id, phone_number) 
            VALUES (%s, %s);""",
                (client_id, phone_number),
            )

    def phone_add(cursor, phone_number, email, name, surname):
        """Функция, позволяющая добавить телефон для существующего клиента"""
        # Находим ID клиента по имеющимся данным
        cursor.execute(
            "SELECT id FROM clients_info WHERE email = %s OR (name = %s AND surname = %s)",
            (email, name, surname),
        )
        client_id = cursor.fetchone()[0]

        # Затем добавляем телефон
        cursor.execute(
            "INSERT INTO client_phone_number (client_id, phone_number) VALUES (%s, %s)",
            (client_id, phone_number),
        )


def client_update(
    cursor, client_id, name=None, surname=None, email=None, phone_number=None
):
    """Функция, позволяющая изменить данные о клиенте"""

    # Обновляем основные данные клиента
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

    # Обновляем телефон (если передан)
    if phone_number:
        cursor.execute(
            "UPDATE client_phone_number SET phone_number = %s WHERE client_id = %s",
            (phone_number, client_id),
        )

    conn.commit()


conn.close()


client_id = input("Введите ID клиента: ")
name = input("Введите новое имя (или Enter чтобы пропустить): ") or None
surname = input("Введите новую фамилию (или Enter чтобы пропустить): ") or None
email = input("Введите новый email (или Enter чтобы пропустить): ") or None
phone_number = input("Введите новый телефон (или Enter чтобы пропустить): ") or None

client_update(cur, client_id, name, surname, email, phone_number)


name = input("введите имя:")
surname = input("введите фамилию:")
email = input("Введите email клиента: ")
phone_number = input("Введите номер телефона: ")
phone_add(cur, phone_number, email, name, surname)

name = input("введите имя:")
surname = input("введите фамилию:")
email = input("введите email:")
phone_number = "введите номер телефона(или нажмите Enter чтобы пропустить):"
# Если пользователь не ввел телефон, передаем None
if not phone_number.strip():
    phone_number = None
new_client(cur, name, surname, email, phone_number)


create_table(cur)

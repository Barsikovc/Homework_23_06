import os
import pyodbc
from dotenv import load_dotenv

load_dotenv()

# Чтение параметров подключения
server = os.getenv('DB_SERVER')
database = os.getenv('DB_NAME')
driver = os.getenv('DB_DRIVER')
username = os.getenv('DB_USER')
password = os.getenv('DB_PASSWORD')

# Формируем строку подключения к master (для создания БД)
if username and password:
    connection_string = f'DRIVER={driver};SERVER={server};DATABASE=master;UID={username};PWD={password}'
else:
    connection_string = f'DRIVER={driver};SERVER={server};DATABASE=master;Trusted_Connection=yes'

def create_database():
    """Создаёт базу данных, если она не существует"""
    try:
        with pyodbc.connect(connection_string, autocommit=True) as conn:
            cursor = conn.cursor()
            cursor.execute(f"SELECT 1 FROM sys.databases WHERE name = '{database}'")
            if not cursor.fetchone():
                cursor.execute(f"CREATE DATABASE {database}")
                print(f"База данных '{database}' успешно создана.")
            else:
                print(f"База данных '{database}' уже существует.")
    except Exception as e:
        print(f"Ошибка при создании БД: {e}")
        raise

def create_table():
    """Создаёт таблицу FruitsAndVegetables, если её нет"""
    db_conn_string = connection_string.replace('master', database)
    try:
        with pyodbc.connect(db_conn_string, autocommit=True) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT 1 FROM INFORMATION_SCHEMA.TABLES 
                WHERE TABLE_NAME = 'FruitsAndVegetables'
            """)
            if not cursor.fetchone():
                create_table_sql = """
                CREATE TABLE FruitsAndVegetables (
                    Id INT IDENTITY(1,1) PRIMARY KEY,
                    Name NVARCHAR(100) UNIQUE NOT NULL,
                    Type NVARCHAR(20) NOT NULL,
                    Color NVARCHAR(30),
                    Calories INT,
                    Description NVARCHAR(255)
                )
                """
                cursor.execute(create_table_sql)
                print("Таблица 'FruitsAndVegetables' создана.")
            else:
                print("Таблица 'FruitsAndVegetables' уже существует.")
    except Exception as e:
        print(f"Ошибка при создании таблицы: {e}")
        raise

def insert_data():
    """Вставляет 10 записей, если таблица пуста"""
    db_conn_string = connection_string.replace('master', database)
    try:
        with pyodbc.connect(db_conn_string, autocommit=True) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM FruitsAndVegetables")
            count = cursor.fetchone()[0]
            if count > 0:
                print(f"В таблице уже есть {count} записей. Вставка пропущена.")
                return

            records = [
                ('Яблоко', 'Фрукт', 'Красный', 52, 'Сладкое, сочное, красное яблоко'),
                ('Банан', 'Фрукт', 'Желтый', 89, 'Длинный, сладкий, богат калием'),
                ('Апельсин', 'Фрукт', 'Оранжевый', 47, 'Цитрусовый, богат витамином C'),
                ('Морковь', 'Овощ', 'Оранжевый', 41, 'Хрустящая, сладкая, источник бета-каротина'),
                ('Брокколи', 'Овощ', 'Зеленый', 34, 'Зелёные соцветия, богата витаминами'),
                ('Помидор', 'Овощ', 'Красный', 18, 'Сочный, часто используется в салатах'),
                ('Огурец', 'Овощ', 'Зеленый', 15, 'Водянистый, освежает'),
                ('Клубника', 'Фрукт', 'Красный', 32, 'Ягода, сладкая, ароматная'),
                ('Виноград', 'Фрукт', 'Фиолетовый', 69, 'Гроздья, сладкие, бывают с косточками'),
                ('Картофель', 'Овощ', 'Коричневый', 77, 'Клубни, крахмалистый, универсальный')
            ]

            insert_sql = """
                INSERT INTO FruitsAndVegetables (Name, Type, Color, Calories, Description)
                VALUES (?, ?, ?, ?, ?)
            """
            for record in records:
                cursor.execute(insert_sql, record)
            print(f"Добавлено {len(records)} записей.")
    except Exception as e:
        print(f"Ошибка при вставке данных: {e}")
        raise

def fetch_data():
    """Выполняет SELECT и возвращает список словарей"""
    db_conn_string = connection_string.replace('master', database)
    try:
        with pyodbc.connect(db_conn_string) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM FruitsAndVegetables ORDER BY Id")
            rows = cursor.fetchall()
            columns = [column[0] for column in cursor.description]
            result = [dict(zip(columns, row)) for row in rows]
            return result
    except Exception as e:
        print(f"Ошибка при выборке данных: {e}")
        raise

def main():
    try:
        create_database()
        create_table()
        insert_data()
        data = fetch_data()
        print("\n--- Данные из таблицы FruitsAndVegetables ---")
        for record in data:
            print(record)
        print(f"\nВсего записей: {len(data)}")
    except Exception as e:
        print(f"Программа завершилась с ошибкой: {e}")

if __name__ == "__main__":
    main()
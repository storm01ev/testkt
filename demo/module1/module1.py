# МОДУЛЬ 1: Создание базы данных магазина обуви

import sqlite3, pandas as pd, os, shutil
from PIL import Image

# Определяем пути к папкам проекта, если их нет создаем
base = os.path.dirname(os.path.dirname(__file__))
import_dir = os.path.join(base, 'import')
os.makedirs(os.path.join(base, 'database'), exist_ok=True)
os.makedirs(os.path.join(base, 'images'), exist_ok=True)

# Копируем фото
for f in os.listdir(import_dir):
    if f.lower().endswith(('.jpg','.png')):
        shutil.copy2(os.path.join(import_dir, f), os.path.join(base, 'images', f))

# Заглушка
Image.new('RGB', (100,100), '#CCCCCC').save(os.path.join(base, 'images', 'picture.png'))

# БД
conn = sqlite3.connect(os.path.join(base, 'database', 'shop.db'))
conn.executescript('''
    PRAGMA foreign_keys=ON;
    CREATE TABLE IF NOT EXISTS Roles(id_role INTEGER PRIMARY KEY, name TEXT UNIQUE);
    CREATE TABLE IF NOT EXISTS Users(id_user INTEGER PRIMARY KEY, full_name TEXT, login TEXT UNIQUE, password TEXT, id_role INTEGER, FOREIGN KEY(id_role) REFERENCES Roles(id_role));
    CREATE TABLE IF NOT EXISTS Categories(id_category INTEGER PRIMARY KEY, name TEXT UNIQUE);
    CREATE TABLE IF NOT EXISTS Manufacturers(id_manufacturer INTEGER PRIMARY KEY, name TEXT UNIQUE);
    CREATE TABLE IF NOT EXISTS Suppliers(id_supplier INTEGER PRIMARY KEY, name TEXT UNIQUE);
    CREATE TABLE IF NOT EXISTS Products(id_product INTEGER PRIMARY KEY, article TEXT UNIQUE, name TEXT, description TEXT, price REAL, discount REAL DEFAULT 0, quantity INTEGER DEFAULT 0, photo TEXT, id_category INTEGER, id_manufacturer INTEGER, id_supplier INTEGER, FOREIGN KEY(id_category) REFERENCES Categories(id_category), FOREIGN KEY(id_manufacturer) REFERENCES Manufacturers(id_manufacturer), FOREIGN KEY(id_supplier) REFERENCES Suppliers(id_supplier));
''')

# Загрузка пользователей
users = pd.read_excel(os.path.join(import_dir, 'user_import.xlsx'))
for role in users['Роль сотрудника'].unique():
    conn.execute('INSERT OR IGNORE INTO Roles(name) VALUES(?)', (role,))
roles = {r[1]:r[0] for r in conn.execute('SELECT * FROM Roles')}
for _, row in users.iterrows():
    conn.execute('INSERT OR IGNORE INTO Users(full_name,login,password,id_role) VALUES(?,?,?,?)',
                (row['ФИО'], row['Логин'], row['Пароль'], roles[row['Роль сотрудника']]))

# Загрузка товаров
products = pd.read_excel(os.path.join(import_dir, 'Tovar.xlsx'))
for col, tbl in [('Категория товара','Categories'),('Производитель','Manufacturers'),('Поставщик','Suppliers')]:
    for val in products[col].unique():
        if pd.notna(val): conn.execute(f'INSERT OR IGNORE INTO {tbl}(name) VALUES(?)', (val,))

cats = {r[1]:r[0] for r in conn.execute('SELECT * FROM Categories')}
mans = {r[1]:r[0] for r in conn.execute('SELECT * FROM Manufacturers')}
sups = {r[1]:r[0] for r in conn.execute('SELECT * FROM Suppliers')}

for _, row in products.iterrows():
    conn.execute('''INSERT OR REPLACE INTO Products 
        (article,name,description,price,discount,quantity,photo,id_category,id_manufacturer,id_supplier)
        VALUES(?,?,?,?,?,?,?,?,?,?)''',
        (row['Артикул'], row['Наименование товара'], str(row['Описание товара']) if pd.notna(row['Описание товара']) else '',
         float(row['Цена']), float(row['Действующая скидка']), int(row['Кол-во на складе']),
         str(row['Фото']) if pd.notna(row['Фото']) else None,
         cats[row['Категория товара']], mans[row['Производитель']], sups[row['Поставщик']]))

conn.commit()
conn.close()
print(' База создана')
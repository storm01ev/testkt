from flask import Flask, render_template, request, session, redirect, url_for
import sqlite3
import os

# Создаем Flask-приложение
app = Flask(__name__)
app.secret_key = 'super-secret-key-123'  # ключ для шифрования сессий (нужен для авторизации)

# Определяем путь к базе данных
base = os.path.dirname(os.path.dirname(__file__))  # поднимаемся на 2 уровня вверх к папке demo/
DB_PATH = os.path.join(base, 'database', 'shop.db')  # полный путь к файлу БД


def get_products():
    #Функция получает все товары из БД с названиями категорий и производителей
    conn = sqlite3.connect(DB_PATH)  # подключаемся к БД
    conn.row_factory = sqlite3.Row  # строки будут возвращаться как словари (а не кортежи)

    # SQL запрос с JOIN для получения связанных данных
    products = conn.execute('''
        SELECT p.*, c.name as cat, m.name as man, s.name as sup
        FROM Products p
        JOIN Categories c ON p.id_category=c.id_category
        JOIN Manufacturers m ON p.id_manufacturer=m.id_manufacturer
        JOIN Suppliers s ON p.id_supplier=s.id_supplier  -- ЭТО ДОБАВИТЬ
    ''').fetchall()  # выполняем запрос и получаем все строки

    conn.close()  # закрываем соединение
    return products  # возвращаем список товаров


@app.route('/')
def index():
    #Главная страница - отображает список товаров
    # render_template подставляет данные в HTML шаблон
    return render_template('index.html', products=get_products())


@app.route('/login', methods=['POST'])  # только POST запросы (данные из формы)
def login():
    """Обработка формы входа - проверяет логин/пароль в БД"""
    conn = sqlite3.connect(DB_PATH)

    # Ищем пользователя с указанным логином и паролем
    user = conn.execute('''
        SELECT u.*, r.name as role 
        FROM Users u JOIN Roles r ON u.id_role=r.id_role 
        WHERE login=? AND password=?
    ''', (request.form['login'], request.form['password'])).fetchone()

    conn.close()

    if user:  # если пользователь найден
        session['user'] = dict(user)  # сохраняем его данные в сессию

    # перенаправляем на главную страницу
    return redirect(url_for('index'))


@app.route('/guest')
def guest():
    """Вход как гость (без авторизации)"""
    # создаем сессию для гостя
    session['user'] = {'full_name': 'Гость', 'role': 'Гость'}
    return redirect(url_for('index'))


@app.route('/logout')
def logout():
    """Выход из системы - удаляем данные пользователя из сессии"""
    session.pop('user', None)  # удаляем ключ 'user' из сессии
    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True)  # запускаем сервер в режиме отладки
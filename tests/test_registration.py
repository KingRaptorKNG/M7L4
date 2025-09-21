import pytest
import sqlite3
import os
from registration.registration import create_db, add_user, authenticate_user, display_users

@pytest.fixture(scope="module")
def setup_database():
    """Фикстура для настройки базы данных перед тестами и её очистки после."""
    create_db()
    yield
    try:
        os.remove('users.db')
    except PermissionError:
        pass

@pytest.fixture
def connection():
    """Фикстура для получения соединения с базой данных и его закрытия после теста."""
    conn = sqlite3.connect('users.db')
    yield conn
    conn.close()


def test_create_db(setup_database, connection):
    """Тест создания базы данных и таблицы пользователей."""
    cursor = connection.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users';")
    table_exists = cursor.fetchone()
    assert table_exists, "Таблица 'users' должна существовать в базе данных."

def test_add_new_user(setup_database, connection):
    """Тест добавления нового пользователя."""
    add_user('testuser', 'testuser@example.com', 'password123')
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM users WHERE username='testuser';")
    user = cursor.fetchone()
    assert user, "Пользователь должен быть добавлен в базу данных."

def test_add_existing_user(setup_database, connection):
    add_user('user', 'user@example.com', 'password123')
    add_user('user', 'user1@example.com', 'password1233')
    cursor = connection.cursor()
    cursor.execute("SELECT COUNT(*) FROM users WHERE username='user';")
    user = cursor.fetchone()
    assert user[0] == 1, "Пользователь с существующим логином не должен быть добавлен."

def test_authenticate_user_success(setup_database):
    add_user('authuser', 'example@example.com', 'securepassword')
    assert authenticate_user('authuser', 'securepassword') == True, "Аутентификация должна быть успешной."

def test_authenticate_user_nonexistent(setup_database):
    assert authenticate_user('nonexistent', 'nopassword') == False, "Аутентификация несуществующего пользователя должна быть неуспешной."

def test_authenticate_user_wrong_password(setup_database):
    add_user('authuser2', 'examplemail@@example.com', 'rightpassword')
    assert authenticate_user('authuser2', 'wrongpassword') == False, "Аутентификация с неправильным паролем должна быть неуспешной."

def test_display_users(setup_database, connection):
    assert display_users() is None, "Функция display_users должна возвращать None."

             

# Возможные варианты тестов:
"""
Тест добавления пользователя с существующим логином.
Тест успешной аутентификации пользователя.
Тест аутентификации несуществующего пользователя.
Тест аутентификации пользователя с неправильным паролем.
Тест отображения списка пользователей.
"""
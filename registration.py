import sqlite3
import re
from datetime import datetime

from PyQt6.QtWidgets import (QWidget,
                             QMessageBox, QLineEdit, QMainWindow)
from PyQt6 import uic

from ww import Warehouse_management_system


class WelcomeWindow(QWidget):

    def __init__(self, stacked_widget):
        super().__init__()
        self.stacked_widget = stacked_widget
        uic.loadUi('welcome_window.ui', self)
        self.connect_signals()

    def connect_signals(self):
        self.loginButton.clicked.connect(self.go_to_login)
        self.registerButton.clicked.connect(self.go_to_register)

    def go_to_login(self):
        self.stacked_widget.setCurrentIndex(1)

    def go_to_register(self):
        self.stacked_widget.setCurrentIndex(2)


class LoginWindow(QWidget):

    def __init__(self, stacked_widget):
        super().__init__()
        self.stacked_widget = stacked_widget
        uic.loadUi("login_window.ui", self)
        self.connect_signals()

    def connect_signals(self):
        self.loginButton.clicked.connect(self.login)
        self.backButton.clicked.connect(self.go_back)
        self.seePassword2.toggled.connect(self.see_password)

    def see_password(self):
        if not self.seePassword2.isChecked():
            self.passwordInput.setEchoMode(QLineEdit.EchoMode.Password)
        else:
            self.passwordInput.setEchoMode(QLineEdit.EchoMode.Normal)

    def login(self):
        login = self.loginInput.text().strip()
        password = self.passwordInput.text()

        if not login or not password:
            QMessageBox.warning(self, "Ошибка", "Заполните все поля!")
            return

        try:
            conn = sqlite3.connect("../warehouse.db")
            cursor = conn.cursor()
            cursor.execute('''
                        SELECT * FROM users WHERE username = ? AND password = ?
                    ''', (login, password))
            user = cursor.fetchone()
            conn.close()

            if user:
                QMessageBox.information(self, "Успех", f"Добро пожаловать, {login}!")
                self.warehouse_window = Warehouse_management_system()
                self.stacked_widget.addWidget(self.warehouse_window)
                self.stacked_widget.setCurrentWidget(self.warehouse_window)
            else:
                QMessageBox.warning(self, "Ошибка", "Неправильно введён логин или пароль")

        except sqlite3.OperationalError as e:
            QMessageBox.warning(self, "Ошибка", f"Ошибка базы данных: {e}")

    def go_back(self):
        self.clear_fields()
        self.stacked_widget.setCurrentIndex(0)

    def clear_fields(self):
        self.loginInput.clear()
        self.passwordInput.clear()


class RegisterWindow(QWidget):

    def __init__(self, stacked_widget):
        super().__init__()
        self.stacked_widget = stacked_widget
        uic.loadUi('register_window.ui', self)
        self.connect_signals()

    def connect_signals(self):
        self.registerButton.clicked.connect(self.register)
        self.backButton.clicked.connect(self.go_back)
        self.passwordInput.textChanged.connect(self.check_password_strength)
        self.seePassword.toggled.connect(self.see_password)

    def see_password(self):
        if not self.seePassword.isChecked():
            self.passwordInput.setEchoMode(QLineEdit.EchoMode.Password)
            self.confirmPasswordInput.setEchoMode(QLineEdit.EchoMode.Password)
        else:
            self.passwordInput.setEchoMode(QLineEdit.EchoMode.Normal)
            self.confirmPasswordInput.setEchoMode(QLineEdit.EchoMode.Normal)

    def check_password_strength(self, password):
        if not password:
            self.passwordStrengthLabel.setText("")
            self.passwordStrengthLabel.setStyleSheet("")
            return

        strength = self.calculate_password_strength(password)

        if strength == "weak":
            self.passwordStrengthLabel.setText("Слабый пароль")
            self.passwordStrengthLabel.setStyleSheet("color: red;")
        elif strength == "medium":
            self.passwordStrengthLabel.setText("Средний пароль")
            self.passwordStrengthLabel.setStyleSheet("color: orange;")
        else:
            self.passwordStrengthLabel.setText("Сильный пароль")
            self.passwordStrengthLabel.setStyleSheet("color: green;")

    def calculate_password_strength(self, password):
        if len(password) < 8:
            return "weak"

        has_letter = bool(re.search(r'[a-zA-Zа-яА-Я]', password))
        has_digit = bool(re.search(r'\d', password))
        has_special = bool(re.search(r'[!@#$%^&*(),.?":{}|<>]', password))

        if has_letter and has_digit and has_special:
            return "strong"
        elif has_letter and has_digit:
            return "medium"
        else:
            return "weak"

    def is_safe_password(self, password):
        if len(password) < 8:
            return False, "Пароль должен содержать минимум 8 символов"

        if not re.search(r'[a-zA-Zа-яА-Я]', password):
            return False, "Пароль должен содержать буквы"

        if not re.search(r'\d', password):
            return False, "Пароль должен содержать цифры"

        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            return False, "Пароль должен содержать специальные символы"

        return True, "Пароль безопасен"

    def register(self):
        login = self.loginInput.text().strip()
        email = self.emailInput.text().strip()
        password = self.passwordInput.text()
        confirm_password = self.confirmPasswordInput.text()

        if not all([login, email, password, confirm_password]):
            QMessageBox.warning(self, "Ошибка", "Заполните все поля!")
            return

        if not re.match(r'^[^@]+@[^@]+\.[^@]+$', email):
            QMessageBox.warning(self, "Ошибка", "Введите корректный email!")
            return

        if password != confirm_password:
            QMessageBox.warning(self, "Ошибка", "Пароли не совпадают!")
            return

        is_safe, message = self.is_safe_password(password)
        if not is_safe:
            QMessageBox.warning(self, "Ненадежный пароль", message)
            return

        try:
            conn = sqlite3.connect("../warehouse.db")
            cursor = conn.cursor()

            cursor.execute('SELECT * FROM users WHERE username = ? OR email = ?', (login, email))
            if cursor.fetchone():
                QMessageBox.warning(self, "Ошибка", "Пользователь с таким логином или email уже существует!")
                return

            cursor.execute('''
                        INSERT INTO users (username, password, email, created_date)
                        VALUES (?, ?, ?, ?)''',
                           (login, password, email, datetime.now().strftime("%H:%M %d.%m.%Y")))

            conn.commit()
            conn.close()

            QMessageBox.information(self, "Успех", f"Пользователь {login} успешно зарегистрирован!")
            self.warehouse_window = Warehouse_management_system()
            self.stacked_widget.addWidget(self.warehouse_window)
            self.stacked_widget.setCurrentWidget(self.warehouse_window)

        except sqlite3.Error as e:
            QMessageBox.warning(self, "Ошибка базы данных", f"Ошибка: {e}")

    def go_back(self):
        self.clear_fields()
        self.stacked_widget.setCurrentIndex(0)

    def clear_fields(self):
        self.loginInput.clear()
        self.emailInput.clear()
        self.passwordInput.clear()
        self.confirmPasswordInput.clear()
        self.passwordStrengthLabel.setText("")
